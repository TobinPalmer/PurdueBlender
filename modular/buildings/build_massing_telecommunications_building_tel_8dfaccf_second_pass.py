"""
Second-pass builder for Rank 63: Telecommunications Building (TEL)
Stable ID: massing_telecommunications_building_tel_8dfaccf
Address: 191 N University Street, West Lafayette, IN 47907 (Purdue GIS FID 199)

Coordinates: Campus world space (identity placement transform per modular/manifest.json),
derived via exact rigid transform from building-aligned local coords (lx, ly, z) anchored
at FID 199 SW corner v27 (-297.1721, -162.4209), theta = -0.1077 deg.
All materials are 100% portable procedural PBR (zero external image files).
All interior lighting is 100% native architectural emissive geometry (zero Blender LIGHT objects).
"""
import bpy
import bmesh
import json
import math
from pathlib import Path
from mathutils import Vector, Matrix

BID = "massing_telecommunications_building_tel_8dfaccf"
COLL_NAME = f"Asset_{BID}"
SCENE_NAME = f"Building_{BID}"
GIS_PATH = Path(f"audit/{BID}/sources/purdue_gis_fid199_tel.json")
ASSET_PATH = Path(f"modular/buildings/{BID}.blend")

# ---------------------------------------------------------------------------
# 1. Exact GIS FID 199 Ring & Building-Aligned Local Frame
# ---------------------------------------------------------------------------
def load_gis_frame():
    gis = json.loads(GIS_PATH.read_text(encoding="utf-8-sig"))["features"][0]
    def lonlat_to_campus(lon, lat):
        return (
            (lon + 86.9137) * 111412.84 * math.cos(math.radians(40.4274)),
            (lat - 40.4274) * 111040.0,
        )
    ring = [lonlat_to_campus(*p) for p in gis["geometry"]["rings"][0]]
    if len(ring) > 1 and math.dist(ring[0], ring[-1]) < 1e-8:
        ring.pop()
    # Origin at v27 (SW corner), axis aligned with West wall v27 -> v28 (+ly = North)
    ox, oy = ring[27]
    dx = ring[28][0] - ring[27][0]
    dy = ring[28][1] - ring[27][1]
    theta = math.atan2(dy, dx) - math.pi / 2.0
    ct, st = math.cos(theta), math.sin(theta)
    lring = [((x - ox) * ct + (y - oy) * st, -(x - ox) * st + (y - oy) * ct) for x, y in ring]
    return ring, lring, ox, oy, ct, st

GIS_RING, LRING, OX, OY, CT, ST = load_gis_frame()

def to_world(lx, ly, z=0.0):
    wx = OX + lx * CT - ly * ST
    wy = OY + lx * ST + ly * CT
    return (wx, wy, z)

def to_local_xy(wx, wy):
    rx, ry = wx - OX, wy - OY
    return (rx * CT + ry * ST, -rx * ST + ry * CT)

# East curved arc parameters (fit to FID 199 v06, v07, v08, v10..v21, RMS < 0.02 m)
ARC_CX, ARC_CY, ARC_R = 10.404, 3.350, 23.026

def arc_x_at_y(ly, r_offset=0.0):
    R = ARC_R + r_offset
    dy = ly - ARC_CY
    val = R * R - dy * dy
    return ARC_CX + math.sqrt(max(0.01, val))

def arc_pt(ang_deg, r_offset=0.0):
    rad = math.radians(ang_deg)
    R = ARC_R + r_offset
    return (ARC_CX + R * math.cos(rad), ARC_CY + R * math.sin(rad))

# Floor & roof vertical datums (Purdue GIS FID 199: F01=0ft, F02=14ft=4.27m, R=28.5ft=8.69m)
Z_L1 = 0.00
Z_L1_CEIL = 3.20       # ACT ceiling in offices/lobby/NOC
Z_L1_VAULT_CEIL = 3.85 # Exposed ceiling in Core Switch Vault
Z_L2 = 4.27            # Finished L2 floor (14.0 ft)
Z_L2_SLAB_BOT = 3.97   # 0.30 m structural L2 slab
Z_L2_CEIL = 7.45       # ACT ceiling on L2
Z_ROOF = 8.69          # Roof deck (28.5 ft)
Z_PARAPET_STD = 9.08   # Standard roof parapet top (matches LiDAR median 9.14m)
Z_PARAPET_HIGH = 9.36  # Raised parapet on NW/NE diaper piers & curved East facade
Z_TOWER_ROOF = 8.85    # NE glass stair tower flat roof top
Z_WT_BOT, Z_WT_TOP = 0.88, 1.04     # Pale limestone water-table band
Z_FR_BOT, Z_FR_TOP = 8.20, 8.36     # Pale limestone upper frieze band
WALL_T = 0.38          # Exterior masonry wall thickness

# ---------------------------------------------------------------------------
# 2. Clean Scene & Procedural PBR Material Library (100% Portable)
# ---------------------------------------------------------------------------
def reset_scene():
    for ob in list(bpy.data.objects):
        bpy.data.objects.remove(ob, do_unlink=True)
    for m in list(bpy.data.meshes):
        bpy.data.meshes.remove(m, do_unlink=True)
    for mat in list(bpy.data.materials):
        bpy.data.materials.remove(mat, do_unlink=True)
    for c in list(bpy.data.collections):
        if c.name != "Collection":
            bpy.data.collections.remove(c)
    scene = bpy.context.scene
    scene.name = SCENE_NAME
    coll = bpy.data.collections.new(COLL_NAME)
    scene.collection.children.link(coll)
    return scene, coll

def make_simple_pbr(name, color, rough=0.5, metal=0.0, spec=0.5, emission=None, emit_str=0.0, alpha=1.0, ior=1.45, noise_scale=0.0, noise_amt=0.0, bump_str=0.0):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (*color[:3], 1.0)
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metal
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = spec
    bsdf.inputs["IOR"].default_value = ior
    bsdf.inputs["Alpha"].default_value = alpha
    if emission is not None and emit_str > 0.0:
        bsdf.inputs["Emission Color"].default_value = (*emission[:3], 1.0)
        bsdf.inputs["Emission Strength"].default_value = emit_str
    if noise_scale > 0.0:
        tc = nt.nodes.new("ShaderNodeTexCoord")
        n = nt.nodes.new("ShaderNodeTexNoise")
        n.inputs["Scale"].default_value = noise_scale
        n.inputs["Detail"].default_value = 6.0
        n.inputs["Roughness"].default_value = 0.6
        nt.links.new(tc.outputs["Object"], n.inputs["Vector"])
        if noise_amt > 0.0:
            mix = nt.nodes.new("ShaderNodeMix")
            mix.data_type = "RGBA"
            mix.inputs["Factor"].default_value = noise_amt
            c1 = (*color[:3], 1.0)
            c2 = (max(0.0, color[0] * 0.78), max(0.0, color[1] * 0.78), max(0.0, color[2] * 0.78), 1.0)
            mix.inputs["A"].default_value = c1
            mix.inputs["B"].default_value = c2
            nt.links.new(n.outputs["Fac"], mix.inputs["Factor"])
            # scale factor down
            mr = nt.nodes.new("ShaderNodeMapRange")
            mr.inputs["To Min"].default_value = 0.0
            mr.inputs["To Max"].default_value = noise_amt
            nt.links.new(n.outputs["Fac"], mr.inputs["Value"])
            nt.links.new(mr.outputs["Result"], mix.inputs["Factor"])
            nt.links.new(mix.outputs["Result"], bsdf.inputs["Base Color"])
        if bump_str > 0.0:
            bmp = nt.nodes.new("ShaderNodeBump")
            bmp.inputs["Strength"].default_value = bump_str
            bmp.inputs["Distance"].default_value = 0.015
            nt.links.new(n.outputs["Fac"], bmp.inputs["Height"])
            nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    mat.diffuse_color = (*color[:3], alpha)
    return mat

def make_brick_material(name, diaper=False):
    """Procedural Purdue red-brown brick with normal-aware U mapping (zero stretching on N/S/E/W/45deg!) and optional diaper."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    geo = nt.nodes.new("ShaderNodeNewGeometry")

    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], sep.inputs["Vector"])

    # Normal-aware horizontal U coordinate: choose X on N/S-facing walls (|Ny| >= |Nx|), Y on E/W-facing walls!
    sep_n = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(geo.outputs["Normal"], sep_n.inputs["Vector"])
    abs_nx = nt.nodes.new("ShaderNodeMath"); abs_nx.operation = "ABSOLUTE"
    nt.links.new(sep_n.outputs["X"], abs_nx.inputs[0])
    abs_ny = nt.nodes.new("ShaderNodeMath"); abs_ny.operation = "ABSOLUTE"
    nt.links.new(sep_n.outputs["Y"], abs_ny.inputs[0])
    use_x = nt.nodes.new("ShaderNodeMath"); use_x.operation = "GREATER_THAN"
    nt.links.new(abs_ny.outputs["Value"], use_x.inputs[0])
    nt.links.new(abs_nx.outputs["Value"], use_x.inputs[1])

    u_mix = nt.nodes.new("ShaderNodeMix")
    u_mix.data_type = "FLOAT"
    nt.links.new(use_x.outputs["Value"], u_mix.inputs["Factor"])
    nt.links.new(sep.outputs["Y"], u_mix.inputs["A"])
    nt.links.new(sep.outputs["X"], u_mix.inputs["B"])

    comb = nt.nodes.new("ShaderNodeCombineXYZ")
    nt.links.new(u_mix.outputs["Result"], comb.inputs["X"])
    nt.links.new(sep.outputs["Z"], comb.inputs["Y"])

    brick = nt.nodes.new("ShaderNodeTexBrick")
    brick.offset = 0.5
    brick.offset_frequency = 2
    brick.squash = 1.0
    brick.inputs["Scale"].default_value = 1.0
    brick.inputs["Brick Width"].default_value = 0.215
    brick.inputs["Row Height"].default_value = 0.068
    brick.inputs["Mortar Size"].default_value = 0.0075
    brick.inputs["Mortar Smooth"].default_value = 0.15
    brick.inputs["Bias"].default_value = 0.0
    brick.inputs["Color1"].default_value = (0.165, 0.040, 0.024, 1.0)
    brick.inputs["Color2"].default_value = (0.095, 0.024, 0.015, 1.0)
    brick.inputs["Mortar"].default_value = (0.25, 0.23, 0.21, 1.0)
    nt.links.new(comb.outputs["Vector"], brick.inputs["Vector"])

    # Subtle large-scale weathering noise
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 1.8
    noise.inputs["Detail"].default_value = 5.0
    nt.links.new(tc.outputs["Object"], noise.inputs["Vector"])

    base_out = brick.outputs["Color"]

    if diaper:
        def make_tri(val_sock, period):
            div = nt.nodes.new("ShaderNodeMath"); div.operation = "DIVIDE"
            div.inputs[1].default_value = period
            nt.links.new(val_sock, div.inputs[0])
            fr = nt.nodes.new("ShaderNodeMath"); fr.operation = "FRACT"
            nt.links.new(div.outputs["Value"], fr.inputs[0])
            sub = nt.nodes.new("ShaderNodeMath"); sub.operation = "SUBTRACT"
            sub.inputs[1].default_value = 0.5
            nt.links.new(fr.outputs["Value"], sub.inputs[0])
            ab = nt.nodes.new("ShaderNodeMath"); ab.operation = "ABSOLUTE"
            nt.links.new(sub.outputs["Value"], ab.inputs[0])
            return ab.outputs["Value"]

        q_u = nt.nodes.new("ShaderNodeMath"); q_u.operation = "SNAP"
        q_u.inputs[1].default_value = 0.108
        nt.links.new(u_mix.outputs["Result"], q_u.inputs[0])
        q_v = nt.nodes.new("ShaderNodeMath"); q_v.operation = "SNAP"
        q_v.inputs[1].default_value = 0.068
        nt.links.new(sep.outputs["Z"], q_v.inputs[0])

        tu = make_tri(q_u.outputs["Value"], 1.08)
        tv = make_tri(q_v.outputs["Value"], 0.816)
        sum_t = nt.nodes.new("ShaderNodeMath"); sum_t.operation = "ADD"
        nt.links.new(tu, sum_t.inputs[0])
        nt.links.new(tv, sum_t.inputs[1])

        dist_d = nt.nodes.new("ShaderNodeMath"); dist_d.operation = "SUBTRACT"
        dist_d.inputs[1].default_value = 0.5
        nt.links.new(sum_t.outputs["Value"], dist_d.inputs[0])
        abs_d = nt.nodes.new("ShaderNodeMath"); abs_d.operation = "ABSOLUTE"
        nt.links.new(dist_d.outputs["Value"], abs_d.inputs[0])

        lt = nt.nodes.new("ShaderNodeMath"); lt.operation = "LESS_THAN"
        lt.inputs[1].default_value = 0.082
        nt.links.new(abs_d.outputs["Value"], lt.inputs[0])

        inv_m = nt.nodes.new("ShaderNodeMath"); inv_m.operation = "GREATER_THAN"
        inv_m.inputs[1].default_value = 0.05
        nt.links.new(brick.outputs["Fac"], inv_m.inputs[0])

        mask = nt.nodes.new("ShaderNodeMath"); mask.operation = "MULTIPLY"
        nt.links.new(lt.outputs["Value"], mask.inputs[0])
        nt.links.new(inv_m.outputs["Value"], mask.inputs[1])

        mix_d = nt.nodes.new("ShaderNodeMix"); mix_d.data_type = "RGBA"
        mix_d.inputs["B"].default_value = (0.024, 0.016, 0.015, 1.0) # dark burnt charcoal header brick
        nt.links.new(mask.outputs["Value"], mix_d.inputs["Factor"])
        nt.links.new(base_out, mix_d.inputs["A"])
        base_out = mix_d.outputs["Result"]

    # Weathering tint mix
    mix_w = nt.nodes.new("ShaderNodeMix"); mix_w.data_type = "RGBA"
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["To Min"].default_value = 0.0
    mr.inputs["To Max"].default_value = 0.16
    nt.links.new(noise.outputs["Fac"], mr.inputs["Value"])
    nt.links.new(mr.outputs["Result"], mix_w.inputs["Factor"])
    nt.links.new(base_out, mix_w.inputs["A"])
    mix_w.inputs["B"].default_value = (0.12, 0.05, 0.04, 1.0)
    nt.links.new(mix_w.outputs["Result"], bsdf.inputs["Base Color"])

    bsdf.inputs["Roughness"].default_value = 0.82
    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = 0.35
    bmp.inputs["Distance"].default_value = 0.012
    nt.links.new(brick.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])

    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    mat.diffuse_color = (0.28, 0.10, 0.07, 1.0)
    return mat

def make_glass_material(name, tint=(0.16, 0.22, 0.24), rough=0.05, transmission=0.72, alpha=0.38):
    """Architectural glazing: clean reflections outside + clear view into NE glass stair tower & NOC."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    # Mix Transparent BSDF and Principled Glossy/Glass using Fresnel so daylight penetrates cleanly into interiors!
    lp = nt.nodes.new("ShaderNodeLightPath")
    fres = nt.nodes.new("ShaderNodeFresnel")
    fres.inputs["IOR"].default_value = 1.48
    transp = nt.nodes.new("ShaderNodeBsdfTransparent")
    transp.inputs["Color"].default_value = (0.82, 0.87, 0.88, 1.0)
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (*tint, 1.0)
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["IOR"].default_value = 1.52
    if "Transmission Weight" in bsdf.inputs:
        bsdf.inputs["Transmission Weight"].default_value = transmission
    bsdf.inputs["Alpha"].default_value = alpha
    # For shadow rays, use pure transparent so sunlight floods the interior naturally!
    mix_vis = nt.nodes.new("ShaderNodeMixShader")
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["To Min"].default_value = alpha * 0.55
    mr.inputs["To Max"].default_value = min(0.88, alpha + 0.35)
    nt.links.new(fres.outputs["Fac"], mr.inputs["Value"])
    nt.links.new(mr.outputs["Result"], mix_vis.inputs["Fac"])
    nt.links.new(transp.outputs["BSDF"], mix_vis.inputs[1])
    nt.links.new(bsdf.outputs["BSDF"], mix_vis.inputs[2])

    mix_sh = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(lp.outputs["Is Shadow Ray"], mix_sh.inputs["Fac"])
    nt.links.new(mix_vis.outputs["Shader"], mix_sh.inputs[1])
    nt.links.new(transp.outputs["BSDF"], mix_sh.inputs[2])
    nt.links.new(mix_sh.outputs["Shader"], out.inputs["Surface"])
    mat.diffuse_color = (*tint, alpha)
    return mat

def make_grid_material(name, base_col, line_col, sx=0.61, sy=0.61, line_w=0.012, rough=0.65, bump=0.12):
    """Procedural 2x2 tile grid (ACT ceilings, raised access floor, ceramic floor/wall tile)."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    brick = nt.nodes.new("ShaderNodeTexBrick")
    brick.offset = 0.0
    brick.inputs["Scale"].default_value = 1.0
    brick.inputs["Brick Width"].default_value = sx
    brick.inputs["Row Height"].default_value = sy
    brick.inputs["Mortar Size"].default_value = line_w
    brick.inputs["Mortar Smooth"].default_value = 0.1
    brick.inputs["Color1"].default_value = (*base_col, 1.0)
    brick.inputs["Color2"].default_value = (base_col[0]*0.96, base_col[1]*0.96, base_col[2]*0.96, 1.0)
    brick.inputs["Mortar"].default_value = (*line_col, 1.0)
    nt.links.new(tc.outputs["Object"], brick.inputs["Vector"])
    nt.links.new(brick.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = rough
    if bump > 0:
        bmp = nt.nodes.new("ShaderNodeBump")
        bmp.inputs["Strength"].default_value = bump
        bmp.inputs["Distance"].default_value = 0.008
        nt.links.new(brick.outputs["Fac"], bmp.inputs["Height"])
        nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    mat.diffuse_color = (*base_col, 1.0)
    return mat

def make_carpet_material(name, c1=(0.17, 0.21, 0.27), c2=(0.13, 0.16, 0.21)):
    """Striated commercial architectural carpet tiles."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    wave = nt.nodes.new("ShaderNodeTexWave")
    wave.wave_type = "BANDS"
    wave.bands_direction = "X"
    wave.inputs["Scale"].default_value = 12.0
    wave.inputs["Distortion"].default_value = 2.5
    wave.inputs["Detail"].default_value = 4.0
    nt.links.new(tc.outputs["Object"], wave.inputs["Vector"])
    mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"
    mix.inputs["A"].default_value = (*c1, 1.0)
    mix.inputs["B"].default_value = (*c2, 1.0)
    nt.links.new(wave.outputs["Fac"], mix.inputs["Factor"])
    nt.links.new(mix.outputs["Result"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.92
    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = 0.18
    bmp.inputs["Distance"].default_value = 0.006
    nt.links.new(wave.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    mat.diffuse_color = (*c1, 1.0)
    return mat

def make_noc_screen_material(name, accent=(0.12, 0.68, 0.95), emit=3.8):
    """Procedural glowing telemetry / network topology display screen for NOC video wall & monitors."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    wave = nt.nodes.new("ShaderNodeTexWave")
    wave.wave_type = "BANDS"
    wave.inputs["Scale"].default_value = 18.0
    wave.inputs["Distortion"].default_value = 3.2
    nt.links.new(tc.outputs["Object"], wave.inputs["Vector"])
    mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"
    mix.inputs["A"].default_value = (0.04, 0.08, 0.14, 1.0)
    mix.inputs["B"].default_value = (*accent, 1.0)
    nt.links.new(wave.outputs["Fac"], mix.inputs["Factor"])
    nt.links.new(mix.outputs["Result"], bsdf.inputs["Base Color"])
    nt.links.new(mix.outputs["Result"], bsdf.inputs["Emission Color"])
    bsdf.inputs["Emission Strength"].default_value = emit
    bsdf.inputs["Roughness"].default_value = 0.15
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    mat.diffuse_color = (*accent, 1.0)
    return mat

def build_materials():
    M = {}
    # Exterior masonry & architectural cladding
    M["brick"] = make_brick_material("TEL_Brick_Running", diaper=False)
    M["brick_diaper"] = make_brick_material("TEL_Brick_Diaper", diaper=True)
    M["limestone"] = make_simple_pbr("TEL_Limestone_Trim", (0.62, 0.59, 0.53), rough=0.72, noise_scale=6.0, noise_amt=0.14, bump_str=0.15)
    M["precast_south"] = make_simple_pbr("TEL_Precast_South_Cream", (0.64, 0.60, 0.52), rough=0.68, noise_scale=3.5, noise_amt=0.08, bump_str=0.08)
    M["precast_reveal"] = make_simple_pbr("TEL_Precast_Reveal_Dark", (0.34, 0.32, 0.28), rough=0.78)
    M["bronze_frame"] = make_simple_pbr("TEL_Bronze_Anodized", (0.055, 0.042, 0.032), rough=0.34, metal=0.72)
    M["glass_tower"] = make_glass_material("TEL_Glass_StairTower", tint=(0.10, 0.17, 0.18), rough=0.04, transmission=0.76, alpha=0.30)
    M["glass_window"] = make_glass_material("TEL_Glass_Window", tint=(0.08, 0.12, 0.14), rough=0.05, transmission=0.68, alpha=0.36)
    M["glass_int"] = make_glass_material("TEL_Glass_Interior", tint=(0.75, 0.85, 0.88), rough=0.03, transmission=0.85, alpha=0.22)
    M["tpo_roof"] = make_simple_pbr("TEL_Roof_TPO_White", (0.77, 0.78, 0.77), rough=0.76, noise_scale=1.6, noise_amt=0.12, bump_str=0.08)
    M["roof_dark"] = make_simple_pbr("TEL_Roof_Tower_Membrane", (0.28, 0.30, 0.32), rough=0.75, noise_scale=3.0, noise_amt=0.10)
    M["rtu_metal"] = make_simple_pbr("TEL_RTU_SheetMetal", (0.64, 0.66, 0.65), rough=0.42, metal=0.65, noise_scale=8.0, noise_amt=0.08)
    M["rtu_louver"] = make_simple_pbr("TEL_RTU_Louver_Dark", (0.18, 0.19, 0.20), rough=0.55, metal=0.55)
    M["galv_steel"] = make_simple_pbr("TEL_Galvanized_Steel", (0.62, 0.64, 0.66), rough=0.38, metal=0.82)
    M["concrete"] = make_simple_pbr("TEL_Concrete_Areaway", (0.56, 0.55, 0.53), rough=0.84, noise_scale=5.0, noise_amt=0.16, bump_str=0.20)
    M["fire_red"] = make_simple_pbr("TEL_Fire_Red", (0.68, 0.06, 0.05), rough=0.32, metal=0.25)
    M["white_sign"] = make_simple_pbr("TEL_Sign_White", (0.92, 0.92, 0.90), rough=0.30)

    # Interior structure, finishes & signature teal stair
    M["teal_steel"] = make_simple_pbr("TEL_Stair_TealSteel", (0.018, 0.165, 0.155), rough=0.35, metal=0.50)
    M["stainless"] = make_simple_pbr("TEL_Stainless_Rail", (0.76, 0.78, 0.80), rough=0.22, metal=0.92)
    M["rubber_nosing"] = make_simple_pbr("TEL_Rubber_Nosing", (0.08, 0.08, 0.09), rough=0.78)
    M["drywall"] = make_simple_pbr("TEL_Drywall_WarmOffWhite", (0.85, 0.83, 0.79), rough=0.82, noise_scale=9.0, noise_amt=0.04, bump_str=0.04)
    M["drywall_accent"] = make_simple_pbr("TEL_Drywall_SlateAccent", (0.30, 0.36, 0.42), rough=0.78)
    M["drywall_vault"] = make_simple_pbr("TEL_Vault_Wall_CoolGray", (0.76, 0.78, 0.80), rough=0.74)
    M["baseboard"] = make_simple_pbr("TEL_Cove_Baseboard", (0.14, 0.13, 0.13), rough=0.52)
    M["terrazzo"] = make_simple_pbr("TEL_Lobby_Terrazzo", (0.70, 0.68, 0.64), rough=0.26, noise_scale=28.0, noise_amt=0.14)
    M["walkoff_mat"] = make_simple_pbr("TEL_Entry_WalkoffMat", (0.14, 0.15, 0.16), rough=0.95)
    M["carpet_noc"] = make_carpet_material("TEL_Carpet_NOC", (0.16, 0.20, 0.26), (0.11, 0.14, 0.19))
    M["carpet_office"] = make_carpet_material("TEL_Carpet_Office", (0.24, 0.26, 0.29), (0.19, 0.21, 0.24))
    M["raised_floor"] = make_grid_material("TEL_RaisedFloor_Access", (0.64, 0.66, 0.69), (0.25, 0.27, 0.30), sx=0.61, sy=0.61, line_w=0.010, rough=0.44, bump=0.08)
    M["act_ceil"] = make_grid_material("TEL_ACT_Ceiling_2x2", (0.88, 0.88, 0.86), (0.66, 0.66, 0.65), sx=0.61, sy=0.61, line_w=0.014, rough=0.86, bump=0.10)
    M["ceramic_floor"] = make_grid_material("TEL_Restroom_FloorTile", (0.74, 0.72, 0.68), (0.48, 0.47, 0.45), sx=0.32, sy=0.32, line_w=0.008, rough=0.35, bump=0.06)
    M["ceramic_wall"] = make_grid_material("TEL_Restroom_WallTile", (0.86, 0.85, 0.82), (0.62, 0.61, 0.59), sx=0.25, sy=0.15, line_w=0.006, rough=0.25, bump=0.05)
    M["wood_oak"] = make_simple_pbr("TEL_Wood_WarmOak", (0.44, 0.28, 0.15), rough=0.42, noise_scale=10.0, noise_amt=0.14, bump_str=0.06)
    M["wood_walnut"] = make_simple_pbr("TEL_Wood_Walnut", (0.22, 0.12, 0.07), rough=0.36, noise_scale=10.0, noise_amt=0.14, bump_str=0.05)
    M["counter_stone"] = make_simple_pbr("TEL_Counter_Granite", (0.26, 0.27, 0.28), rough=0.22, noise_scale=24.0, noise_amt=0.16)
    M["fabric_chair"] = make_simple_pbr("TEL_Chair_MeshCharcoal", (0.12, 0.13, 0.15), rough=0.88)
    M["leather_lounge"] = make_simple_pbr("TEL_Lounge_Leather", (0.26, 0.16, 0.10), rough=0.44)
    M["rack_black"] = make_simple_pbr("TEL_Rack_MatteBlack", (0.06, 0.065, 0.075), rough=0.45, metal=0.65)
    M["rack_face"] = make_simple_pbr("TEL_Server_Faceplate", (0.14, 0.15, 0.17), rough=0.38, metal=0.72)
    M["cable_yellow"] = make_simple_pbr("TEL_FiberTray_Yellow", (0.86, 0.64, 0.06), rough=0.40, metal=0.15)
    M["cable_blue"] = make_simple_pbr("TEL_Patch_Blue", (0.09, 0.34, 0.72), rough=0.45)
    M["crac_white"] = make_simple_pbr("TEL_CRAC_Cabinet", (0.82, 0.83, 0.84), rough=0.36, metal=0.35)
    M["whiteboard"] = make_simple_pbr("TEL_Whiteboard_Gloss", (0.94, 0.95, 0.96), rough=0.12)
    M["mirror"] = make_simple_pbr("TEL_Restroom_Mirror", (0.92, 0.94, 0.95), rough=0.02, metal=0.98)
    M["porcelain"] = make_simple_pbr("TEL_Porcelain_White", (0.93, 0.93, 0.92), rough=0.14)
    M["partition_slate"] = make_simple_pbr("TEL_Restroom_Partition", (0.28, 0.32, 0.36), rough=0.44)
    M["book_gold"] = make_simple_pbr("TEL_Book_PurdueGold", (0.72, 0.56, 0.22), rough=0.65)
    M["book_navy"] = make_simple_pbr("TEL_Book_Navy", (0.09, 0.14, 0.28), rough=0.68)
    M["book_burgundy"] = make_simple_pbr("TEL_Book_Burgundy", (0.36, 0.08, 0.09), rough=0.68)

    # 100% Native Emissive Architectural Lighting & Displays
    M["led_troffer"] = make_simple_pbr("TEL_Emissive_LED_Troffer", (1.0, 0.97, 0.92), rough=0.20, emission=(1.0, 0.96, 0.88), emit_str=11.0)
    M["led_linear"] = make_simple_pbr("TEL_Emissive_LED_Linear", (0.96, 0.98, 1.0), rough=0.20, emission=(0.95, 0.97, 1.0), emit_str=18.0)
    M["led_downlight"] = make_simple_pbr("TEL_Emissive_Downlight", (1.0, 0.95, 0.86), rough=0.20, emission=(1.0, 0.93, 0.82), emit_str=14.0)
    M["led_green"] = make_simple_pbr("TEL_Emissive_StatusGreen", (0.10, 0.95, 0.35), rough=0.20, emission=(0.10, 0.95, 0.35), emit_str=8.0)
    M["led_amber"] = make_simple_pbr("TEL_Emissive_StatusAmber", (0.98, 0.65, 0.08), rough=0.20, emission=(0.98, 0.65, 0.08), emit_str=7.0)
    M["led_cyan"] = make_simple_pbr("TEL_Emissive_StatusCyan", (0.10, 0.78, 0.98), rough=0.20, emission=(0.10, 0.78, 0.98), emit_str=7.5)
    M["exit_sign"] = make_simple_pbr("TEL_Emissive_ExitSign", (0.95, 0.12, 0.10), rough=0.20, emission=(0.95, 0.10, 0.08), emit_str=6.5)
    M["noc_screen_1"] = make_noc_screen_material("TEL_NOC_Screen_Cyan", (0.14, 0.66, 0.94), emit=3.6)
    M["noc_screen_2"] = make_noc_screen_material("TEL_NOC_Screen_Gold", (0.86, 0.66, 0.18), emit=3.4)
    M["noc_screen_3"] = make_noc_screen_material("TEL_NOC_Screen_Green", (0.16, 0.76, 0.44), emit=3.4)
    return M

# ---------------------------------------------------------------------------
# 3. Clean BMesh Geometry Builder (Local -> Campus World Space, Zero Z-Fight)
# ---------------------------------------------------------------------------
class MeshBuilder:
    def __init__(self, name, materials):
        self.name = name
        self.materials = materials
        self.bm = bmesh.new()
        self.mat_list = []
        self.mat_map = {}

    def mat_idx(self, mat_key):
        if mat_key not in self.mat_map:
            self.mat_map[mat_key] = len(self.mat_list)
            self.mat_list.append(self.materials[mat_key])
        return self.mat_map[mat_key]

    def _add_face(self, pts_world, mat_key):
        verts = [self.bm.verts.new(p) for p in pts_world]
        try:
            f = self.bm.faces.new(verts)
            f.material_index = self.mat_idx(mat_key)
            f.smooth = False
            return f
        except ValueError:
            return None

    def box(self, x0, x1, y0, y1, z0, z1, mat_key, face_mats=None):
        """Axis-aligned box in local (lx, ly, z) coordinates transformed to exact campus world space.
        face_mats optional dict: keys 'bottom','top','south','north','west','east' -> mat_key.
        """
        if abs(x1 - x0) < 1e-5 or abs(y1 - y0) < 1e-5 or abs(z1 - z0) < 1e-5:
            return
        if x0 > x1: x0, x1 = x1, x0
        if y0 > y1: y0, y1 = y1, y0
        if z0 > z1: z0, z1 = z1, z0
        pts = [
            to_world(x0, y0, z0), to_world(x1, y0, z0), to_world(x1, y1, z0), to_world(x0, y1, z0),
            to_world(x0, y0, z1), to_world(x1, y0, z1), to_world(x1, y1, z1), to_world(x0, y1, z1),
        ]
        vs = [self.bm.verts.new(p) for p in pts]
        fm = face_mats or {}
        specs = [
            ((0, 3, 2, 1), fm.get("bottom", mat_key)),
            ((4, 5, 6, 7), fm.get("top", mat_key)),
            ((0, 1, 5, 4), fm.get("south", mat_key)),
            ((2, 3, 7, 6), fm.get("north", mat_key)),
            ((3, 0, 4, 7), fm.get("west", mat_key)),
            ((1, 2, 6, 5), fm.get("east", mat_key)),
        ]
        for idxs, mk in specs:
            if mk is None:
                continue
            try:
                f = self.bm.faces.new([vs[i] for i in idxs])
                f.material_index = self.mat_idx(mk)
                f.smooth = False
            except ValueError:
                pass

    def prism_poly(self, poly_xy, z0, z1, mat_side, mat_top=None, mat_bot=None):
        """Extrude a CCW 2D polygon in local (lx, ly) from z0 to z1."""
        n = len(poly_xy)
        if n < 3 or abs(z1 - z0) < 1e-5:
            return
        # Ensure CCW
        area = sum(poly_xy[i][0]*poly_xy[(i+1)%n][1] - poly_xy[(i+1)%n][0]*poly_xy[i][1] for i in range(n))
        if area < 0:
            poly_xy = list(reversed(poly_xy))
        vb = [self.bm.verts.new(to_world(x, y, z0)) for x, y in poly_xy]
        vt = [self.bm.verts.new(to_world(x, y, z1)) for x, y in poly_xy]
        mt = mat_top if mat_top is not None else mat_side
        mb = mat_bot if mat_bot is not None else mat_side
        if mb is not None:
            try:
                f = self.bm.faces.new(list(reversed(vb)))
                f.material_index = self.mat_idx(mb)
            except ValueError:
                pass
        if mt is not None:
            try:
                f = self.bm.faces.new(vt)
                f.material_index = self.mat_idx(mt)
            except ValueError:
                pass
        if mat_side is not None:
            for i in range(n):
                j = (i + 1) % n
                try:
                    f = self.bm.faces.new([vb[i], vb[j], vt[j], vt[i]])
                    f.material_index = self.mat_idx(mat_side)
                except ValueError:
                    pass

    def cylinder(self, cx, cy, z0, z1, r, mat_key, segs=16):
        pts = [(cx + r * math.cos(2*math.pi*i/segs), cy + r * math.sin(2*math.pi*i/segs)) for i in range(segs)]
        self.prism_poly(pts, z0, z1, mat_key, mat_key, mat_key)

    def horiz_cyl_x(self, x0, x1, cy, cz, r, mat_key, segs=12):
        pts0 = [self.bm.verts.new(to_world(x0, cy + r*math.cos(2*math.pi*i/segs), cz + r*math.sin(2*math.pi*i/segs))) for i in range(segs)]
        pts1 = [self.bm.verts.new(to_world(x1, cy + r*math.cos(2*math.pi*i/segs), cz + r*math.sin(2*math.pi*i/segs))) for i in range(segs)]
        mi = self.mat_idx(mat_key)
        for i in range(segs):
            j = (i + 1) % segs
            try:
                f = self.bm.faces.new([pts0[i], pts1[i], pts1[j], pts0[j]])
                f.material_index = mi
            except ValueError:
                pass
        for ring_v, rev in [(pts0, True), (pts1, False)]:
            try:
                f = self.bm.faces.new(list(reversed(ring_v)) if rev else ring_v)
                f.material_index = mi
            except ValueError:
                pass

    def horiz_cyl_y(self, cx, y0, y1, cz, r, mat_key, segs=12):
        pts0 = [self.bm.verts.new(to_world(cx + r*math.cos(2*math.pi*i/segs), y0, cz + r*math.sin(2*math.pi*i/segs))) for i in range(segs)]
        pts1 = [self.bm.verts.new(to_world(cx + r*math.cos(2*math.pi*i/segs), y1, cz + r*math.sin(2*math.pi*i/segs))) for i in range(segs)]
        mi = self.mat_idx(mat_key)
        for i in range(segs):
            j = (i + 1) % segs
            try:
                f = self.bm.faces.new([pts0[i], pts0[j], pts1[j], pts1[i]])
                f.material_index = mi
            except ValueError:
                pass
        for ring_v, rev in [(pts0, False), (pts1, True)]:
            try:
                f = self.bm.faces.new(list(reversed(ring_v)) if rev else ring_v)
                f.material_index = mi
            except ValueError:
                pass

    def sloped_prism_y(self, x0, x1, y0, z0_bot, z0_top, y1, z1_bot, z1_top, mat_key):
        """Sloped beam/stringer/handrail running along Y from (y0, z0) to (y1, z1)."""
        pts = [
            to_world(x0, y0, z0_bot), to_world(x1, y0, z0_bot),
            to_world(x1, y1, z1_bot), to_world(x0, y1, z1_bot),
            to_world(x0, y0, z0_top), to_world(x1, y0, z0_top),
            to_world(x1, y1, z1_top), to_world(x0, y1, z1_top),
        ]
        vs = [self.bm.verts.new(p) for p in pts]
        mi = self.mat_idx(mat_key)
        for idxs in [(0,3,2,1), (4,5,6,7), (0,1,5,4), (2,3,7,6), (3,0,4,7), (1,2,6,5)]:
            try:
                f = self.bm.faces.new([vs[i] for i in idxs])
                f.material_index = mi
            except ValueError:
                pass

    def curved_wall_shell(self, pts_outer, pts_inner, z0, z1, mat_out, mat_in, mat_top=None, mat_bot=None, cap_ends=True):
        """Build a clean thick curved wall between outer and inner polyline lists of equal length."""
        n = len(pts_outer)
        if n < 2 or abs(z1 - z0) < 1e-5:
            return
        mt = mat_top if mat_top is not None else mat_out
        mb = mat_bot if mat_bot is not None else mat_out
        ob = [self.bm.verts.new(to_world(x, y, z0)) for x, y in pts_outer]
        ot = [self.bm.verts.new(to_world(x, y, z1)) for x, y in pts_outer]
        ib = [self.bm.verts.new(to_world(x, y, z0)) for x, y in pts_inner]
        it = [self.bm.verts.new(to_world(x, y, z1)) for x, y in pts_inner]
        for i in range(n - 1):
            for vs, mk in [
                ([ob[i], ob[i+1], ot[i+1], ot[i]], mat_out),
                ([ib[i+1], ib[i], it[i], it[i+1]], mat_in),
                ([ot[i], ot[i+1], it[i+1], it[i]], mt),
                ([ib[i], ib[i+1], ob[i+1], ob[i]], mb),
            ]:
                if mk is None:
                    continue
                try:
                    f = self.bm.faces.new(vs)
                    f.material_index = self.mat_idx(mk)
                except ValueError:
                    pass
        if cap_ends:
            for vs in ([ib[0], ob[0], ot[0], it[0]], [ob[-1], ib[-1], it[-1], ot[-1]]):
                try:
                    f = self.bm.faces.new(vs)
                    f.material_index = self.mat_idx(mat_out)
                except ValueError:
                    pass

    def finalize(self, coll):
        bmesh.ops.recalc_face_normals(self.bm, faces=self.bm.faces)
        mesh = bpy.data.meshes.new(self.name)
        self.bm.to_mesh(mesh)
        self.bm.free()
        for m in self.mat_list:
            mesh.materials.append(m)
        mesh.update()
        obj = bpy.data.objects.new(self.name, mesh)
        coll.objects.link(obj)
        return obj

# ---------------------------------------------------------------------------
# 4. Reusable Window & Architectural Assembly Helpers
# ---------------------------------------------------------------------------
def add_2x2_window_north(mb, x0, x1, y_out, y_in, z0, z1):
    """Recessed dark-bronze 2x2 square window on North wall (+Y exterior), with plastered interior reveal (zero coplanar)."""
    yf_out = y_out - 0.08
    yf_in = y_out - 0.16
    fw = 0.065
    eps = 0.004
    # Frame perimeter cleanly inset eps inside brick cutout
    mb.box(x0 + eps, x1 - eps, yf_in, yf_out, z0 + eps, z0 + fw, "bronze_frame")
    mb.box(x0 + eps, x1 - eps, yf_in, yf_out, z1 - fw, z1 - eps, "bronze_frame")
    mb.box(x0 + eps, x0 + fw, yf_in, yf_out, z0 + fw + eps, z1 - fw - eps, "bronze_frame")
    mb.box(x1 - fw, x1 - eps, yf_in, yf_out, z0 + fw + eps, z1 - fw - eps, "bronze_frame")
    # Sloped exterior dark-bronze drip sill projecting outside brick face (cleanly separated from masonry)
    mb.box(x0 + eps, x1 - eps, yf_out + eps, y_out + 0.025, z0 + 0.006, z0 + 0.042, "bronze_frame")
    # 2x2 cross mullions (offset slightly in depth so vertical/horizontal never Z-fight)
    xm = 0.5 * (x0 + x1)
    zm = 0.5 * (z0 + z1)
    mw = 0.024
    mb.box(xm - mw, xm + mw, yf_in + 0.012, yf_out - 0.012, z0 + fw + eps, z1 - fw - eps, "bronze_frame")
    mb.box(x0 + fw + eps, xm - mw - eps, yf_in + 0.016, yf_out - 0.016, zm - mw, zm + mw, "bronze_frame")
    mb.box(xm + mw + eps, x1 - fw - eps, yf_in + 0.016, yf_out - 0.016, zm - mw, zm + mw, "bronze_frame")
    # Glazing panes
    yg0, yg1 = yf_in + 0.034, yf_in + 0.046
    for xa, xb in [(x0 + fw + eps, xm - mw - eps), (xm + mw + eps, x1 - fw - eps)]:
        for za, zb in [(z0 + fw + eps, zm - mw - eps), (zm + mw + eps, z1 - fw - eps)]:
            mb.box(xa, xb, yg0, yg1, za, zb, "glass_window")
    # Plastered interior window jambs/head & stone sill (strictly inside cutout with eps clearance)
    mb.box(x0 + eps, x1 - eps, y_in + eps, yf_in - eps, z1 - 0.022, z1 - eps, "drywall")
    mb.box(x0 + eps, x0 + 0.022, y_in + eps, yf_in - eps, z0 + 0.038, z1 - 0.026, "drywall")
    mb.box(x1 - 0.022, x1 - eps, y_in + eps, yf_in - eps, z0 + 0.038, z1 - 0.026, "drywall")
    mb.box(x0 + eps, x1 - eps, y_in - 0.025, yf_in - eps, z0 + eps, z0 + 0.034, "limestone")

def add_2x2_window_west(mb, y0, y1, x_out, x_in, z0, z1):
    """Recessed dark-bronze 2x2 square window on West wall (-X exterior, zero coplanar)."""
    xf_out = x_out + 0.08
    xf_in = x_out + 0.16
    fw = 0.065
    eps = 0.004
    mb.box(xf_out, xf_in, y0 + eps, y1 - eps, z0 + eps, z0 + fw, "bronze_frame")
    mb.box(xf_out, xf_in, y0 + eps, y1 - eps, z1 - fw, z1 - eps, "bronze_frame")
    mb.box(xf_out, xf_in, y0 + eps, y0 + fw, z0 + fw + eps, z1 - fw - eps, "bronze_frame")
    mb.box(xf_out, xf_in, y1 - fw, y1 - eps, z0 + fw + eps, z1 - fw - eps, "bronze_frame")
    mb.box(x_out - 0.025, xf_out - eps, y0 + eps, y1 - eps, z0 + 0.006, z0 + 0.042, "bronze_frame")
    ym = 0.5 * (y0 + y1)
    zm = 0.5 * (z0 + z1)
    mw = 0.024
    mb.box(xf_out + 0.012, xf_in - 0.012, ym - mw, ym + mw, z0 + fw + eps, z1 - fw - eps, "bronze_frame")
    mb.box(xf_out + 0.016, xf_in - 0.016, y0 + fw + eps, ym - mw - eps, zm - mw, zm + mw, "bronze_frame")
    mb.box(xf_out + 0.016, xf_in - 0.016, ym + mw + eps, y1 - fw - eps, zm - mw, zm + mw, "bronze_frame")
    xg0, xg1 = xf_out + 0.034, xf_out + 0.046
    for ya, yb in [(y0 + fw + eps, ym - mw - eps), (ym + mw + eps, y1 - fw - eps)]:
        for za, zb in [(z0 + fw + eps, zm - mw - eps), (zm + mw + eps, z1 - fw - eps)]:
            mb.box(xg0, xg1, ya, yb, za, zb, "glass_window")
    mb.box(xf_in + eps, x_in - eps, y0 + eps, y1 - eps, z1 - 0.022, z1 - eps, "drywall")
    mb.box(xf_in + eps, x_in - eps, y0 + eps, y0 + 0.022, z0 + 0.038, z1 - 0.026, "drywall")
    mb.box(xf_in + eps, x_in - eps, y1 - 0.022, y1 - eps, z0 + 0.038, z1 - 0.026, "drywall")
    mb.box(xf_in + eps, x_in + 0.025, y0 + eps, y1 - eps, z0 + eps, z0 + 0.034, "limestone")

def add_2x2_window_south(mb, x0, x1, y_out, y_in, z0, z1):
    """Recessed dark-bronze 2x2 square window on South wall (-Y exterior, SE brick bay, zero coplanar)."""
    yf_out = y_out + 0.08
    yf_in = y_out + 0.16
    fw = 0.065
    eps = 0.004
    mb.box(x0 + eps, x1 - eps, yf_out, yf_in, z0 + eps, z0 + fw, "bronze_frame")
    mb.box(x0 + eps, x1 - eps, yf_out, yf_in, z1 - fw, z1 - eps, "bronze_frame")
    mb.box(x0 + eps, x0 + fw, yf_out, yf_in, z0 + fw + eps, z1 - fw - eps, "bronze_frame")
    mb.box(x1 - fw, x1 - eps, yf_out, yf_in, z0 + fw + eps, z1 - fw - eps, "bronze_frame")
    mb.box(x0 + eps, x1 - eps, y_out - 0.025, yf_out - eps, z0 + 0.006, z0 + 0.042, "bronze_frame")
    xm = 0.5 * (x0 + x1)
    zm = 0.5 * (z0 + z1)
    mw = 0.024
    mb.box(xm - mw, xm + mw, yf_out + 0.012, yf_in - 0.012, z0 + fw + eps, z1 - fw - eps, "bronze_frame")
    mb.box(x0 + fw + eps, xm - mw - eps, yf_out + 0.016, yf_in - 0.016, zm - mw, zm + mw, "bronze_frame")
    mb.box(xm + mw + eps, x1 - fw - eps, yf_out + 0.016, yf_in - 0.016, zm - mw, zm + mw, "bronze_frame")
    yg0, yg1 = yf_out + 0.034, yf_out + 0.046
    for xa, xb in [(x0 + fw + eps, xm - mw - eps), (xm + mw + eps, x1 - fw - eps)]:
        for za, zb in [(z0 + fw + eps, zm - mw - eps), (zm + mw + eps, z1 - fw - eps)]:
            mb.box(xa, xb, yg0, yg1, za, zb, "glass_window")
    mb.box(x0 + eps, x1 - eps, yf_in + eps, y_in - eps, z1 - 0.022, z1 - eps, "drywall")
    mb.box(x0 + eps, x0 + 0.022, yf_in + eps, y_in - eps, z0 + 0.038, z1 - 0.026, "drywall")
    mb.box(x1 - 0.022, x1 - eps, yf_in + eps, y_in - eps, z0 + 0.038, z1 - 0.026, "drywall")
    mb.box(x0 + eps, x1 - eps, yf_in + eps, y_in + 0.025, z0 + eps, z0 + 0.034, "limestone")

def add_wall_with_openings_x(mb, x0, x1, y_out, y_in, z0, z1, openings, mat_out, mat_in, mat_top=None):
    """Build an E-W wall cleanly cut around rectangular openings [(ox0, ox1, oz0, oz1), ...]."""
    y_lo, y_hi = min(y_out, y_in), max(y_out, y_in)
    face_m = {
        "north": mat_out if y_out > y_in else mat_in,
        "south": mat_in if y_out > y_in else mat_out,
        "top": mat_top if mat_top else mat_out,
        "bottom": mat_out,
        "west": mat_out,
        "east": mat_out,
    }
    xs = sorted(set([x0, x1] + [v for op in openings for v in (op[0], op[1]) if x0 < v < x1]))
    zs = sorted(set([z0, z1] + [v for op in openings for v in (op[2], op[3]) if z0 < v < z1]))
    for i in range(len(xs) - 1):
        xa, xb = xs[i], xs[i+1]
        xm = 0.5 * (xa + xb)
        for j in range(len(zs) - 1):
            za, zb = zs[j], zs[j+1]
            zm = 0.5 * (za + zb)
            if any(op[0] < xm < op[1] and op[2] < zm < op[3] for op in openings):
                continue
            mb.box(xa, xb, y_lo, y_hi, za, zb, mat_out, face_mats=face_m)

def add_wall_with_openings_y(mb, y0, y1, x_out, x_in, z0, z1, openings, mat_out, mat_in, mat_top=None):
    """Build a N-S wall cleanly cut around rectangular openings [(oy0, oy1, oz0, oz1), ...]."""
    x_lo, x_hi = min(x_out, x_in), max(x_out, x_in)
    face_m = {
        "west": mat_out if x_out < x_in else mat_in,
        "east": mat_in if x_out < x_in else mat_out,
        "top": mat_top if mat_top else mat_out,
        "bottom": mat_out,
        "south": mat_out,
        "north": mat_out,
    }
    ys = sorted(set([y0, y1] + [v for op in openings for v in (op[0], op[1]) if y0 < v < y1]))
    zs = sorted(set([z0, z1] + [v for op in openings for v in (op[2], op[3]) if z0 < v < z1]))
    for i in range(len(ys) - 1):
        ya, yb = ys[i], ys[i+1]
        ym = 0.5 * (ya + yb)
        for j in range(len(zs) - 1):
            za, zb = zs[j], zs[j+1]
            zm = 0.5 * (za + zb)
            if any(op[0] < ym < op[1] and op[2] < zm < op[3] for op in openings):
                continue
            mb.box(x_lo, x_hi, ya, yb, za, zb, mat_out, face_mats=face_m)

# ---------------------------------------------------------------------------
# 5. Build Exterior Shell, Trim, Fenestration, Glass Stair Tower & Roof
# ---------------------------------------------------------------------------
def build_exterior(M, coll):
    ext = MeshBuilder("TEL_Exterior_Shell", M)
    trim = MeshBuilder("TEL_Exterior_Trim_Coping", M)
    glz = MeshBuilder("TEL_Exterior_Glazing_Mullions", M)
    roof = MeshBuilder("TEL_Roof_And_Mechanical", M)

    # Exact local coordinates of the 29-vertex FID 199 outline
    # West wall: lx=0.000, ly=0.000..18.505
    # NW recessed north wall: lx=0.000..3.656, ly=18.505
    # NW diaper pier: lx=3.656..7.439, ly=18.505..19.114 (raised parapet)
    # Central north recessed wall: lx=7.439..22.326, ly=18.505
    # NE diaper pier: lx=22.326..27.167, ly=18.505..19.138 (raised parapet)
    # Curved east wall: v06..v08 -> arc behind stair tower -> v10..v21 -> v22 (33.433, -0.966)
    # SE brick bay: lx=29.281..33.433, ly=-0.966..0.076
    # South cream precast expansion wall: lx=3.540..29.281, ly=0.076
    # SW brick corner return: lx=0.000..3.540, ly=0.000

    # --- A. WEST FACADE (lx=0.000..0.38, ly=0.000..18.505) ---
    # L2 windows: 3 square 2x2 windows (sv_07, sv_08)
    w_l2_wins = [(13.10, 14.75, 5.45, 7.15), (6.50, 8.15, 5.45, 7.15), (1.35, 2.95, 5.45, 7.15)]
    # L1 openings: steel service door (y=5.45..7.05, z=0..2.28), small horiz window (y=3.45..4.65, z=1.45..2.28), SW covered alcove opening (y=0.45..2.65, z=0..2.85)
    w_l1_ops = [(5.45, 7.05, 0.00, 2.28), (3.45, 4.65, 1.45, 2.28), (0.45, 2.65, 0.00, 2.85)]
    # Split vertically around limestone water-table (0.88..1.04) and frieze (8.20..8.36) so ZERO coplanar overlap!
    add_wall_with_openings_y(ext, 0.00, 18.505, 0.00, WALL_T, 0.00, Z_WT_BOT, w_l1_ops, "brick", "drywall")
    add_wall_with_openings_y(trim, 0.00, 18.505, -0.015, WALL_T, Z_WT_BOT, Z_WT_TOP, w_l1_ops, "limestone", "drywall")
    add_wall_with_openings_y(ext, 0.00, 18.505, 0.00, WALL_T, Z_WT_TOP, Z_FR_BOT, w_l1_ops + w_l2_wins, "brick", "drywall")
    add_wall_with_openings_y(trim, 0.00, 18.505, -0.015, WALL_T, Z_FR_BOT, Z_FR_TOP, [], "limestone", "drywall")
    add_wall_with_openings_y(ext, 0.00, 18.505, 0.00, WALL_T, Z_FR_TOP, Z_PARAPET_STD - 0.14, [], "brick", "brick")
    trim.box(-0.04, WALL_T + 0.03, -0.02, 18.525, Z_PARAPET_STD - 0.14, Z_PARAPET_STD, "limestone")

    # West L2 windows
    for y0, y1, z0, z1 in w_l2_wins:
        add_2x2_window_west(glz, y0, y1, 0.00, WALL_T, z0, z1)
    # West L1 small horizontal window (2-pane)
    glz.box(0.08, 0.16, 3.45, 4.65, 1.45, 1.51, "bronze_frame")
    glz.box(0.08, 0.16, 3.45, 4.65, 2.22, 2.28, "bronze_frame")
    glz.box(0.08, 0.16, 3.45, 3.51, 1.51, 2.22, "bronze_frame")
    glz.box(0.08, 0.16, 4.59, 4.65, 1.51, 2.22, "bronze_frame")
    glz.box(0.09, 0.15, 4.03, 4.07, 1.51, 2.22, "bronze_frame")
    glz.box(0.11, 0.13, 3.51, 4.03, 1.51, 2.22, "glass_window")
    glz.box(0.11, 0.13, 4.07, 4.59, 1.51, 2.22, "glass_window")
    # West L1 dark-bronze steel service double door (y=5.45..7.05)
    glz.box(0.06, 0.18, 5.45, 7.05, 2.21, 2.28, "bronze_frame")
    glz.box(0.06, 0.18, 5.45, 5.52, 0.00, 2.21, "bronze_frame")
    glz.box(0.06, 0.18, 6.98, 7.05, 0.00, 2.21, "bronze_frame")
    glz.box(0.09, 0.15, 5.52, 6.23, 0.02, 2.21, "bronze_frame")
    glz.box(0.09, 0.15, 6.27, 6.98, 0.02, 2.21, "bronze_frame")
    glz.box(0.03, 0.08, 6.12, 6.18, 0.96, 1.12, "stainless")
    glz.box(0.03, 0.08, 6.32, 6.38, 0.96, 1.12, "stainless")
    # West SW recessed covered alcove (x=0.38..1.65, y=0.45..2.65, z=0..2.85)
    ext.box(0.38, 1.65, 0.35, 0.45, 0.00, 2.85, "brick")
    ext.box(0.38, 1.65, 2.65, 2.75, 0.00, 2.85, "brick")
    ext.box(0.38, 1.65, 0.45, 2.65, 2.85, 2.98, "drywall")
    ext.box(1.55, 1.65, 0.45, 2.65, 0.00, 2.85, "bronze_frame") # recessed exit door wall
    glz.box(1.50, 1.54, 1.05, 2.05, 0.04, 2.20, "bronze_frame") # exit door leaf
    glz.box(1.48, 1.50, 1.25, 1.85, 1.10, 1.95, "glass_window") # vision lite
    glz.box(0.85, 1.15, 1.40, 1.70, 2.82, 2.85, "led_downlight") # alcove soffit light
    # Exterior utility gas piping manifold on West wall (sv_08)
    roof.cylinder(-0.22, 10.6, 0.00, 1.45, 0.045, "galv_steel", 10)
    roof.cylinder(-0.22, 11.4, 0.00, 1.45, 0.045, "galv_steel", 10)
    roof.horiz_cyl_y(-0.22, 10.55, 11.45, 1.42, 0.042, "galv_steel", 10)
    roof.box(-0.30, -0.10, 10.82, 11.18, 0.85, 1.28, "galv_steel")

    # --- B. NORTH FACADE ---
    # B1. NW recessed bay (lx=0.38..3.656, ly=18.505)
    add_wall_with_openings_x(ext, WALL_T, 3.656, 18.505, 18.505 - WALL_T, 0.00, Z_WT_BOT, [], "brick", "drywall")
    add_wall_with_openings_x(trim, WALL_T, 3.656, 18.520, 18.505 - WALL_T, Z_WT_BOT, Z_WT_TOP, [], "limestone", "drywall")
    add_wall_with_openings_x(ext, WALL_T, 3.656, 18.505, 18.505 - WALL_T, Z_WT_TOP, Z_FR_BOT, [], "brick", "drywall")
    add_wall_with_openings_x(trim, WALL_T, 3.656, 18.520, 18.505 - WALL_T, Z_FR_BOT, Z_FR_TOP, [], "limestone", "drywall")
    add_wall_with_openings_x(ext, WALL_T, 3.656, 18.505, 18.505 - WALL_T, Z_FR_TOP, Z_PARAPET_STD - 0.14, [], "brick", "brick")
    trim.box(WALL_T, 3.656, 18.505 - WALL_T - 0.03, 18.545, Z_PARAPET_STD - 0.14, Z_PARAPET_STD, "limestone")
    # Red fire alarm bell & white FDC placard on NW recessed wall (sv_07, sv_08)
    roof.horiz_cyl_y(2.15, 18.51, 18.59, 4.75, 0.14, "fire_red", 14)
    roof.box(2.02, 2.28, 18.51, 18.54, 4.10, 4.38, "white_sign")

    # B2. NW Projecting Diaper-Brick Pier (lx=3.656..7.439, ly=18.505..19.114, raised parapet Z=9.36)
    def add_north_pier(x0, x1, y_back, y_front, z_par):
        # Solid masonry pier projection with interior wall lining along y_back - WALL_T
        ext.box(x0, x1, y_back - WALL_T, y_front, 0.00, Z_WT_BOT, "brick", face_mats={"south": "drywall"})
        trim.box(x0 - 0.015, x1 + 0.015, y_back - WALL_T, y_front + 0.015, Z_WT_BOT, Z_WT_TOP, "limestone", face_mats={"south": "drywall"})
        ext.box(x0, x1, y_back - WALL_T, y_front, Z_WT_TOP, Z_FR_BOT, "brick_diaper", face_mats={"south": "drywall"})
        trim.box(x0 - 0.015, x1 + 0.015, y_back - WALL_T, y_front + 0.015, Z_FR_BOT, Z_FR_TOP, "limestone", face_mats={"south": "drywall"})
        ext.box(x0, x1, y_back - WALL_T, y_front, Z_FR_TOP, z_par - 0.14, "brick")
        trim.box(x0 - 0.04, x1 + 0.04, y_back - WALL_T - 0.03, y_front + 0.04, z_par - 0.14, z_par, "limestone")

    add_north_pier(3.656, 7.439, 18.505, 19.114, Z_PARAPET_HIGH)

    # B3. Central North Recessed Bay (lx=7.439..22.326, ly=18.505)
    # Level 1 recessed continuous 14-bay ribbon curtain wall: x=7.80..21.96, z=0.96..3.26, recessed 0.42m!
    # Level 2: EXACTLY 3 evenly spaced square 2x2 windows (sv_04, sv_05, sv_06, sv_07)
    n_l2_wins = [
        (9.35, 11.00, 5.45, 7.15),
        (14.05, 15.70, 5.45, 7.15),
        (18.75, 20.40, 5.45, 7.15),
    ]
    n_l1_rib = [(7.80, 21.96, 0.96, 3.26)]
    add_wall_with_openings_x(ext, 7.439, 22.326, 18.505, 18.505 - WALL_T, 0.00, 0.96, [], "brick", "drywall")
    # Dark steel lintel & recessed wall above L1 ribbon
    add_wall_with_openings_x(ext, 7.439, 22.326, 18.505, 18.505 - WALL_T, 0.96, Z_FR_BOT, n_l1_rib + n_l2_wins, "brick", "drywall")
    add_wall_with_openings_x(trim, 7.439, 22.326, 18.520, 18.505 - WALL_T, Z_FR_BOT, Z_FR_TOP, [], "limestone", "drywall")
    add_wall_with_openings_x(ext, 7.439, 22.326, 18.505, 18.505 - WALL_T, Z_FR_TOP, Z_PARAPET_STD - 0.14, [], "brick", "brick")
    trim.box(7.439, 22.326, 18.505 - WALL_T - 0.03, 18.545, Z_PARAPET_STD - 0.14, Z_PARAPET_STD, "limestone")

    # Recessed 14-bay x 3-tier North Level 1 Ribbon Curtain Wall (recessed behind brick soffit, zero coplanar)
    rx0, rx1, rz0, rz1 = 7.80, 21.96, 0.96, 3.26
    y_rib_out = 18.505 - 0.30
    y_rib_in = 18.505 - 0.42
    # Deep brick soffit return & bronze lintel angle (inset 0.004m inside masonry cutout)
    glz.box(rx0 + 0.004, rx1 - 0.004, y_rib_out, 18.515, rz1 - 0.05, rz1 - 0.004, "bronze_frame")
    # Deep interior stone sill (strictly inside cutout with 0.004m clearance)
    glz.box(rx0 + 0.004, rx1 - 0.004, 18.505 - WALL_T - 0.05, y_rib_out - 0.004, rz0 + 0.004, rz0 + 0.040, "limestone")
    # 14 vertical bays x 3 horizontal tiers
    nbays = 14
    bw = (rx1 - rx0) / nbays
    z_tiers = [rz0 + 0.044, rz0 + 0.74, rz0 + 1.52, rz1 - 0.054]
    for i in range(nbays + 1):
        xm = rx0 + i * bw
        hw = 0.030 if i in (0, nbays) else 0.022
        xa_m = max(rx0 + 0.005, xm - hw)
        xb_m = min(rx1 - 0.005, xm + hw)
        glz.box(xa_m, xb_m, y_rib_in, y_rib_out, z_tiers[0], z_tiers[-1], "bronze_frame")
    for zt in z_tiers:
        za_t = max(z_tiers[0] + 0.002, zt - 0.020)
        zb_t = min(z_tiers[-1] - 0.002, zt + 0.020)
        for i in range(nbays):
            xa = rx0 + i * bw + 0.026
            xb = rx0 + (i + 1) * bw - 0.026
            glz.box(xa, xb, y_rib_in + 0.012, y_rib_out - 0.012, za_t, zb_t, "bronze_frame")
    for i in range(nbays):
        xa = rx0 + i * bw + 0.026
        xb = rx0 + (i + 1) * bw - 0.026
        for t in range(3):
            za = z_tiers[t] + 0.024
            zb = z_tiers[t + 1] - 0.024
            glz.box(xa, xb, y_rib_in + 0.046, y_rib_in + 0.062, za, zb, "glass_window")

    # 3 Concrete Basement Areaway Window Wells with Galvanized Grates hugging the North wall (sv_04, sv_05, sv_06)
    for ax in [10.2, 14.88, 19.55]:
        # Concrete perimeter curb walls (hollow well with dark pit bottom + steel grate bars!)
        roof.box(ax - 1.35, ax + 1.35, 18.51, 18.63, 0.00, 0.36, "concrete")
        roof.box(ax - 1.35, ax + 1.35, 18.97, 19.09, 0.00, 0.36, "concrete")
        roof.box(ax - 1.35, ax - 1.23, 18.63, 18.97, 0.00, 0.36, "concrete")
        roof.box(ax + 1.23, ax + 1.35, 18.63, 18.97, 0.00, 0.36, "concrete")
        roof.box(ax - 1.23, ax + 1.23, 18.63, 18.97, 0.01, 0.24, "rack_black")
        for gx in range(-10, 11):
            roof.box(ax + gx * 0.115 - 0.014, ax + gx * 0.115 + 0.014, 18.64, 18.96, 0.32, 0.36, "galv_steel")
        for gy in [18.72, 18.88]:
            roof.box(ax - 1.22, ax + 1.22, gy - 0.010, gy + 0.010, 0.33, 0.355, "galv_steel")

    # North L2 3 square 2x2 windows
    for x0, x1, z0, z1 in n_l2_wins:
        add_2x2_window_north(glz, x0, x1, 18.505, 18.505 - WALL_T, z0, z1)

    # B4. NE Projecting Diaper-Brick Pier (lx=22.326..27.167, ly=18.505..19.138, raised parapet)
    add_north_pier(22.326, 27.167, 18.505, 19.138, Z_PARAPET_HIGH)

    # --- C. SWEEPING CURVED EAST BRICK WALL + RECESSED MAIN ENTRY + NE GLASS STAIR TOWER ---
    # C1. Upper curved arc behind the NE glass stair tower: ang 43.29 deg (v06) -> 24.03 deg (v10)
    # Below Z=8.55, the glass stair tower opens into the stair interior, while the curved brick attic
    # sweeps gracefully behind/over the north curve from v06 -> v08 (full height) and v08 -> v10 (upper parapet arc)!
    arc_n_segs = 6
    pts_v06_v08_out = [arc_pt(43.29 + (39.10 - 43.29) * k / 4.0, 0.0) for k in range(5)]
    pts_v06_v08_in  = [arc_pt(43.29 + (39.10 - 43.29) * k / 4.0, -WALL_T) for k in range(5)]
    ext.curved_wall_shell(pts_v06_v08_out, pts_v06_v08_in, 0.00, Z_WT_BOT, "brick", "drywall")
    trim.curved_wall_shell([arc_pt(43.29 + (39.10 - 43.29) * k / 4.0, 0.015) for k in range(5)], pts_v06_v08_in, Z_WT_BOT, Z_WT_TOP, "limestone", "drywall")
    ext.curved_wall_shell(pts_v06_v08_out, pts_v06_v08_in, Z_WT_TOP, Z_FR_BOT, "brick_diaper", "drywall")
    trim.curved_wall_shell([arc_pt(43.29 + (39.10 - 43.29) * k / 4.0, 0.015) for k in range(5)], pts_v06_v08_in, Z_FR_BOT, Z_FR_TOP, "limestone", "drywall")
    ext.curved_wall_shell(pts_v06_v08_out, pts_v06_v08_in, Z_FR_TOP, Z_PARAPET_HIGH - 0.14, "brick", "brick")
    trim.curved_wall_shell([arc_pt(43.29 + (39.10 - 43.29) * k / 4.0, 0.04) for k in range(5)], [arc_pt(43.29 + (39.10 - 43.29) * k / 4.0, -WALL_T - 0.03) for k in range(5)], Z_PARAPET_HIGH - 0.14, Z_PARAPET_HIGH, "limestone", "limestone")

    # Curved brick spandrel/parapet bridging behind top of NE glass stair tower (ang 39.10 -> 24.03, Z = 8.45..Z_PARAPET_HIGH)
    pts_top_out = [arc_pt(39.10 + (24.03 - 39.10) * k / 8.0, 0.0) for k in range(9)]
    pts_top_in  = [arc_pt(39.10 + (24.03 - 39.10) * k / 8.0, -WALL_T) for k in range(9)]
    ext.curved_wall_shell(pts_top_out, pts_top_in, Z_ROOF - 0.25, Z_PARAPET_HIGH - 0.14, "brick", "brick")
    trim.curved_wall_shell([arc_pt(39.10 + (24.03 - 39.10) * k / 8.0, 0.04) for k in range(9)], [arc_pt(39.10 + (24.03 - 39.10) * k / 8.0, -WALL_T - 0.03) for k in range(9)], Z_PARAPET_HIGH - 0.14, Z_PARAPET_HIGH, "limestone", "limestone")

    # C2. Main Curved East Diaper-Brick Facade (SEAMLESS continuous upper sweep from ang=24.03 to -1.10!)
    # Upper curved body (Z=2.98..Z_PARAPET_HIGH) spans continuously with zero vertical joint!
    n_up = 22
    po_u = [arc_pt(24.03 + (-1.10 - 24.03) * k / n_up, 0.0) for k in range(n_up + 1)]
    pi_u = [arc_pt(24.03 + (-1.10 - 24.03) * k / n_up, -WALL_T) for k in range(n_up + 1)]
    po_u_tr = [arc_pt(24.03 + (-1.10 - 24.03) * k / n_up, 0.015) for k in range(n_up + 1)]
    po_u_cp = [arc_pt(24.03 + (-1.10 - 24.03) * k / n_up, 0.04) for k in range(n_up + 1)]
    pi_u_cp = [arc_pt(24.03 + (-1.10 - 24.03) * k / n_up, -WALL_T - 0.03) for k in range(n_up + 1)]
    ext.curved_wall_shell(po_u, pi_u, 2.98, Z_FR_BOT, "brick_diaper", "drywall")
    trim.curved_wall_shell(po_u_tr, pi_u, Z_FR_BOT, Z_FR_TOP, "limestone", "drywall")
    ext.curved_wall_shell(po_u, pi_u, Z_FR_TOP, Z_PARAPET_HIGH - 0.14, "brick", "brick")
    trim.curved_wall_shell(po_u_cp, pi_u_cp, Z_PARAPET_HIGH - 0.14, Z_PARAPET_HIGH, "limestone", "limestone")

    # Lower curved body south of recessed entry (ang=14.50 -> -1.10, Z=0.00..2.98)
    n_lo = 14
    po_l = [arc_pt(14.50 + (-1.10 - 14.50) * k / n_lo, 0.0) for k in range(n_lo + 1)]
    pi_l = [arc_pt(14.50 + (-1.10 - 14.50) * k / n_lo, -WALL_T) for k in range(n_lo + 1)]
    po_l_tr = [arc_pt(14.50 + (-1.10 - 14.50) * k / n_lo, 0.015) for k in range(n_lo + 1)]
    ext.curved_wall_shell(po_l, pi_l, 0.00, Z_WT_BOT, "brick", "drywall")
    trim.curved_wall_shell(po_l_tr, pi_l, Z_WT_BOT, Z_WT_TOP, "limestone", "drywall")
    ext.curved_wall_shell(po_l, pi_l, Z_WT_TOP, 2.98, "brick_diaper", "drywall")

    # Straight East face of SE brick bay (v21 -> v22: lx=33.44, ly=2.91 -> -0.966)
    x_se_e = 33.44
    add_wall_with_openings_y(ext, -0.966, 2.91, x_se_e, x_se_e - WALL_T, 0.00, Z_WT_BOT, [], "brick", "drywall")
    add_wall_with_openings_y(trim, -0.966, 2.91, x_se_e + 0.015, x_se_e - WALL_T, Z_WT_BOT, Z_WT_TOP, [], "limestone", "drywall")
    add_wall_with_openings_y(ext, -0.966, 2.91, x_se_e, x_se_e - WALL_T, Z_WT_TOP, Z_FR_BOT, [], "brick_diaper", "drywall")
    add_wall_with_openings_y(trim, -0.966, 2.91, x_se_e + 0.015, x_se_e - WALL_T, Z_FR_BOT, Z_FR_TOP, [], "limestone", "drywall")
    add_wall_with_openings_y(ext, -0.966, 2.91, x_se_e, x_se_e - WALL_T, Z_FR_TOP, Z_PARAPET_HIGH - 0.14, [], "brick", "brick")
    trim.box(x_se_e - WALL_T - 0.03, x_se_e + 0.04, -1.006, 2.91, Z_PARAPET_HIGH - 0.14, Z_PARAPET_HIGH, "limestone")

    # C3. Recessed Main Entrance Porch & Dark-Bronze Glazed Storefront (strictly tucked inside curved brick wall!)
    x_entry = 30.20
    x_arc_entry_s = arc_x_at_y(9.12, -WALL_T)
    ext.box(x_entry, x_arc_entry_s, 8.74, 9.12, 0.00, Z_WT_BOT, "brick", face_mats={"south": "drywall"})
    trim.box(x_entry, x_arc_entry_s, 8.74, 9.135, Z_WT_BOT, Z_WT_TOP, "limestone", face_mats={"south": "drywall"})
    ext.box(x_entry, x_arc_entry_s, 8.74, 9.12, Z_WT_TOP, 2.98, "brick", face_mats={"south": "drywall"})
    # Curved entry soffit strictly tucked inside outer arc so ZERO ledge pokes out!
    soff_poly = [(x_entry, 9.12)] + [arc_pt(14.50 + (24.03 - 14.50) * k / 8.0, -0.06) for k in range(9)] + [(x_entry, 12.72)]
    ext.prism_poly(soff_poly, 2.92, 2.975, "drywall", mat_top="drywall", mat_bot="drywall")
    for dy_l in [10.2, 11.7]:
        glz.box(x_entry + 0.45, x_entry + 0.70, dy_l - 0.12, dy_l + 0.12, 2.90, 2.918, "led_downlight")
    # Dark-bronze storefront frame at x=x_entry (ly=9.12..12.72, Z=0..2.92)
    # Paired double glass doors on south half (ly=9.30..11.10, Z=0..2.22), transom above, 2 sidelight bays north (11.10..12.72)
    glz.box(x_entry - 0.06, x_entry + 0.06, 9.12, 12.72, 2.84, 2.92, "bronze_frame") # head
    glz.box(x_entry - 0.06, x_entry + 0.06, 9.12, 12.72, 2.22, 2.30, "bronze_frame") # transom bar
    glz.box(x_entry - 0.06, x_entry + 0.06, 11.10, 12.72, 0.00, 0.12, "bronze_frame") # sidelight sill
    for ym in [9.16, 11.10, 11.91, 12.68]:
        glz.box(x_entry - 0.06, x_entry + 0.06, ym - 0.04, ym + 0.04, 0.00, 2.84, "bronze_frame")
    # Double door leaves with dark bronze stiles & horizontal push bars
    for dya, dyb in [(9.22, 10.13), (10.17, 11.04)]:
        glz.box(x_entry - 0.03, x_entry + 0.03, dya, dyb, 0.02, 0.24, "bronze_frame") # bottom rail
        glz.box(x_entry - 0.03, x_entry + 0.03, dya, dyb, 2.10, 2.22, "bronze_frame") # top rail
        glz.box(x_entry - 0.03, x_entry + 0.03, dya, dya + 0.09, 0.24, 2.10, "bronze_frame")
        glz.box(x_entry - 0.03, x_entry + 0.03, dyb - 0.09, dyb, 0.24, 2.10, "bronze_frame")
        glz.box(x_entry - 0.01, x_entry + 0.01, dya + 0.09, dyb - 0.09, 0.24, 2.10, "glass_tower")
        glz.box(x_entry + 0.04, x_entry + 0.08, dya + 0.14, dyb - 0.14, 0.98, 1.04, "bronze_frame") # exterior pull/push bar
    # Transom glass & north sidelight glass panes
    for ya, yb in [(9.20, 11.06), (11.14, 11.87), (11.95, 12.64)]:
        glz.box(x_entry - 0.01, x_entry + 0.01, ya, yb, 2.30, 2.84, "glass_tower")
    for ya, yb in [(11.14, 11.87), (11.95, 12.64)]:
        glz.box(x_entry - 0.01, x_entry + 0.01, ya, yb, 0.12, 2.22, "glass_tower")
    # Small white "Telecommunications Building" nameplate strip on north sidelight (sv_01, sv_02)
    glz.box(x_entry + 0.015, x_entry + 0.025, 11.24, 11.80, 1.98, 2.08, "white_sign")

    # C4. ICONIC NE GLASS CURTAIN-WALL STAIR TOWER (v08->v09->v10: lx=28.27..31.42, ly=12.72..17.87, Z=0.0..8.85)
    # East face: 5 bays wide (ly=12.72..17.87 = 5.15 m) x 9 vertical glass tiers!
    # North face: 3 bays wide (lx=28.27..31.42 = 3.15 m) x 9 vertical glass tiers!
    tx0, tx1 = 28.270, 31.417
    ty0, ty1 = 12.719, 17.867
    tz_base, tz_top = 0.06, 8.68
    n_tiers = 9
    tier_h = (tz_top - tz_base) / n_tiers
    # Dark bronze base plinth & top fascia cap of glass tower
    glz.box(tx0, tx1, ty0, ty1, 0.00, tz_base, "bronze_frame", face_mats={"top": "terrazzo"})
    glz.box(tx0 - 0.02, tx1 + 0.06, ty0 - 0.02, ty1 + 0.06, tz_top, Z_TOWER_ROOF, "bronze_frame", face_mats={"top": "roof_dark"})
    # Corner structural steel/bronze column at NE corner (tx1, ty1)
    glz.box(tx1 - 0.14, tx1 + 0.04, ty1 - 0.14, ty1 + 0.04, 0.00, tz_top, "bronze_frame")
    # East curtain wall (5 bays x 9 tiers) - zero coplanar mullion overlaps
    for i in range(6):
        ym = ty0 + (ty1 - ty0) * i / 5.0
        if i == 5:
            continue  # NE corner column already covers i=5
        glz.box(tx1 - 0.12, tx1 + 0.04, ym - 0.030, ym + 0.030, tz_base + 0.004, tz_top - 0.004, "bronze_frame")
    for k in range(n_tiers + 1):
        zm = tz_base + k * tier_h
        za_m, zb_m = max(tz_base + 0.006, zm - 0.026), min(tz_top - 0.006, zm + 0.026)
        for i in range(5):
            ya = ty0 + (ty1 - ty0) * i / 5.0 + 0.034
            yb = ty0 + (ty1 - ty0) * (i + 1) / 5.0 - (0.145 if i == 4 else 0.034)
            glz.box(tx1 - 0.095, tx1 + 0.025, ya, yb, za_m, zb_m, "bronze_frame")
    for i in range(5):
        ya = ty0 + (ty1 - ty0) * i / 5.0 + 0.034
        yb = ty0 + (ty1 - ty0) * (i + 1) / 5.0 - (0.145 if i == 4 else 0.034)
        for k in range(n_tiers):
            za = tz_base + k * tier_h + 0.028
            zb = tz_base + (k + 1) * tier_h - 0.028
            glz.box(tx1 - 0.042, tx1 - 0.024, ya, yb, za, zb, "glass_tower")
    # North curtain wall (3 bays x 9 tiers) - zero coplanar mullion overlaps
    for i in range(3):
        xm = tx0 + (tx1 - tx0) * i / 3.0
        glz.box(xm - 0.030, xm + 0.030, ty1 - 0.12, ty1 + 0.04, tz_base + 0.004, tz_top - 0.004, "bronze_frame")
    for k in range(n_tiers + 1):
        zm = tz_base + k * tier_h
        za_m, zb_m = max(tz_base + 0.006, zm - 0.026), min(tz_top - 0.006, zm + 0.026)
        for i in range(3):
            xa = tx0 + (tx1 - tx0) * i / 3.0 + 0.034
            xb = tx0 + (tx1 - tx0) * (i + 1) / 3.0 - (0.145 if i == 2 else 0.034)
            glz.box(xa, xb, ty1 - 0.095, ty1 + 0.025, za_m, zb_m, "bronze_frame")
    for i in range(3):
        xa = tx0 + (tx1 - tx0) * i / 3.0 + 0.034
        xb = tx0 + (tx1 - tx0) * (i + 1) / 3.0 - (0.145 if i == 2 else 0.034)
        for k in range(n_tiers):
            za = tz_base + k * tier_h + 0.028
            zb = tz_base + (k + 1) * tier_h - 0.028
            glz.box(xa, xb, ty1 - 0.042, ty1 - 0.024, za, zb, "glass_tower")
    # South return glass side at Level 1 connecting stair tower to recessed entry (ly=12.719, lx=30.20..31.42, Z=0.06..2.98)
    for k in range(4):
        zm = tz_base + k * tier_h
        glz.box(x_entry, tx1, ty0 - 0.04, ty0 + 0.04, zm - 0.028, zm + 0.028, "bronze_frame")
    for k in range(3):
        za = tz_base + k * tier_h + 0.028
        zb = tz_base + (k + 1) * tier_h - 0.028
        glz.box(x_entry + 0.06, tx1 - 0.04, ty0 - 0.01, ty0 + 0.01, za, zb, "glass_tower")

    # --- D. SOUTH FACADE ---
    # D1. SE Projecting Red-Brick Bay (lx=29.281..33.44, ly=-0.966, projecting 1.042m south)
    # Houses 2 stacked square 2x2 windows (sv_11, sv_13, sv_14): L1 & L2!
    se_wins = [(30.52, 32.16, 1.45, 3.10), (30.52, 32.16, 5.45, 7.15)]
    add_wall_with_openings_x(ext, 29.281, x_se_e - WALL_T, -0.966, -0.966 + WALL_T, 0.00, Z_WT_BOT, [], "brick", "drywall")
    add_wall_with_openings_x(trim, 29.281, x_se_e - WALL_T, -0.981, -0.966 + WALL_T, Z_WT_BOT, Z_WT_TOP, [], "limestone", "drywall")
    add_wall_with_openings_x(ext, 29.281, x_se_e - WALL_T, -0.966, -0.966 + WALL_T, Z_WT_TOP, Z_FR_BOT, se_wins, "brick_diaper", "drywall")
    add_wall_with_openings_x(trim, 29.281, x_se_e - WALL_T, -0.981, -0.966 + WALL_T, Z_FR_BOT, Z_FR_TOP, [], "limestone", "drywall")
    add_wall_with_openings_x(ext, 29.281, x_se_e - WALL_T, -0.966, -0.966 + WALL_T, Z_FR_TOP, Z_PARAPET_HIGH - 0.14, [], "brick", "brick")
    trim.box(29.241, x_se_e - WALL_T, -1.006, -0.966 + WALL_T + 0.03, Z_PARAPET_HIGH - 0.14, Z_PARAPET_HIGH, "limestone")
    # West cheek return of SE projecting brick bay (lx=29.281..29.661, ly=-0.966..0.456)
    add_wall_with_openings_y(ext, -0.966 + WALL_T, 0.076 + WALL_T, 29.281, 29.281 + WALL_T, 0.00, Z_WT_BOT, [], "brick", "drywall")
    add_wall_with_openings_y(trim, -0.966 + WALL_T, 0.076 + WALL_T, 29.266, 29.281 + WALL_T, Z_WT_BOT, Z_WT_TOP, [], "limestone", "drywall")
    add_wall_with_openings_y(ext, -0.966 + WALL_T, 0.076 + WALL_T, 29.281, 29.281 + WALL_T, Z_WT_TOP, Z_FR_BOT, [], "brick", "drywall")
    add_wall_with_openings_y(trim, -0.966 + WALL_T, 0.076 + WALL_T, 29.266, 29.281 + WALL_T, Z_FR_BOT, Z_FR_TOP, [], "limestone", "drywall")
    add_wall_with_openings_y(ext, -0.966 + WALL_T, 0.076 + WALL_T, 29.281, 29.281 + WALL_T, Z_FR_TOP, Z_PARAPET_HIGH - 0.14, [], "brick", "brick")
    trim.box(29.241, 29.281 + WALL_T + 0.03, -0.966 + WALL_T, 0.076 + WALL_T + 0.03, Z_PARAPET_HIGH - 0.14, Z_PARAPET_HIGH, "limestone")
    # SE stacked 2x2 windows
    for x0, x1, z0, z1 in se_wins:
        add_2x2_window_south(glz, x0, x1, -0.966, -0.966 + WALL_T, z0, z1)

    # D2. CENTRAL SOUTH CREAM PRECAST HORIZONTALLY-RIBBED EXPANSION WALL (lx=3.540..29.281, ly=0.076)
    # 100% photo-verified in sv_12, sv_13, sv_14, sv_18: 10 horizontal cream courses separated by 9 dark recessed reveal grooves, ZERO windows!
    n_courses = 10
    z_top_s = Z_PARAPET_STD - 0.12
    ch = z_top_s / n_courses
    rev_h = 0.042
    for c in range(n_courses):
        za = c * ch + (rev_h * 0.5 if c > 0 else 0.0)
        zb = (c + 1) * ch - (rev_h * 0.5 if c < n_courses - 1 else 0.0)
        ext.box(3.540, 29.281, 0.076, 0.076 + WALL_T, za, zb, "precast_south", face_mats={"north": "drywall_vault"})
        if c < n_courses - 1:
            # Recessed dark reveal strip cleanly recessed 0.035m inward (zero Z-fighting!)
            ext.box(3.540, 29.281, 0.076 + 0.035, 0.076 + WALL_T, zb, zb + rev_h, "precast_reveal", face_mats={"north": "drywall_vault"})
    # Buff metal/limestone coping cap along top of south expansion wall
    trim.box(3.540, 29.281, 0.04, 0.076 + WALL_T + 0.03, z_top_s, Z_PARAPET_STD, "limestone")

    # D3. SW Red-Brick Corner Return (lx=0.38..3.540, ly=0.000)
    add_wall_with_openings_x(ext, WALL_T, 3.540, 0.000, WALL_T, 0.00, Z_WT_BOT, [], "brick", "drywall")
    add_wall_with_openings_x(trim, WALL_T, 3.540, -0.015, WALL_T, Z_WT_BOT, Z_WT_TOP, [], "limestone", "drywall")
    add_wall_with_openings_x(ext, WALL_T, 3.540, 0.000, WALL_T, Z_WT_TOP, Z_FR_BOT, [], "brick", "drywall")
    add_wall_with_openings_x(trim, WALL_T, 3.540, -0.015, WALL_T, Z_FR_BOT, Z_FR_TOP, [], "limestone", "drywall")
    add_wall_with_openings_x(ext, WALL_T, 3.540, 0.000, WALL_T, Z_FR_TOP, Z_PARAPET_STD - 0.14, [], "brick", "brick")
    trim.box(WALL_T, 3.540, -0.04, WALL_T + 0.03, Z_PARAPET_STD - 0.14, Z_PARAPET_STD, "limestone")

    # --- E. MAIN ROOF DECK (Z_ROOF=8.69, bright off-white TPO membrane matching indiana_current_ortho_tel.jpg) ---
    # Build exact inner roof deck polygon inset by WALL_T inside the exterior parapet walls
    roof_poly = [
        (WALL_T, WALL_T),
        (3.540, WALL_T),
        (3.540, 0.076 + WALL_T),
        (29.281 + WALL_T, 0.076 + WALL_T),
        (29.281 + WALL_T, -0.966 + WALL_T),
        (x_se_e - WALL_T, -0.966 + WALL_T),
        (x_se_e - WALL_T, 2.91),
    ]
    for k in range(1, 20):
        ang = -1.10 + (43.29 - (-1.10)) * k / 20.0
        roof_poly.append(arc_pt(ang, -WALL_T))
    roof_poly.extend([
        (27.167, 19.138 - WALL_T + 0.06),
        (22.332, 19.138 - WALL_T),
        (22.332, 18.505 - WALL_T - 0.006),
        (7.433, 18.505 - WALL_T - 0.006),
        (7.433, 19.114 - WALL_T - 0.006),
        (3.662, 19.114 - WALL_T - 0.006),
        (3.662, 18.505 - WALL_T - 0.006),
        (WALL_T + 0.006, 18.505 - WALL_T - 0.006),
    ])
    roof.prism_poly(roof_poly, Z_ROOF - 0.30, Z_ROOF, "tpo_roof", mat_top="tpo_roof", mat_bot="drywall")
    # Small corner coping cap sealing NE pier-to-curve junction cleanly
    trim.box(27.05, 27.32, 18.70, 19.18, Z_PARAPET_HIGH - 0.14, Z_PARAPET_HIGH, "limestone")

    # --- F. ROOFTOP MECHANICAL EQUIPMENT (Exact layout from indiana_current_ortho_tel.jpg!) ---
    def add_3fan_rtu(cx, cy, sx=3.20, sy=1.75, h=1.35):
        # Curb
        roof.box(cx - sx/2 + 0.10, cx + sx/2 - 0.10, cy - sy/2 + 0.10, cy + sy/2 - 0.10, Z_ROOF, Z_ROOF + 0.25, "rtu_louver")
        # Main cabinet
        roof.box(cx - sx/2, cx + sx/2, cy - sy/2, cy + sy/2, Z_ROOF + 0.25, Z_ROOF + 0.25 + h, "rtu_metal")
        # Louvered side panels (offset 0.015m to avoid Z-fighting)
        roof.box(cx - sx/2 + 0.22, cx + sx/2 - 0.22, cy - sy/2 - 0.02, cy - sy/2, Z_ROOF + 0.42, Z_ROOF + 0.10 + h, "rtu_louver")
        roof.box(cx - sx/2 + 0.22, cx + sx/2 - 0.22, cy + sy/2, cy + sy/2 + 0.02, Z_ROOF + 0.42, Z_ROOF + 0.10 + h, "rtu_louver")
        # 3 top circular condenser fan shrouds
        for fi in (-1, 0, 1):
            fx = cx + fi * (sx * 0.29)
            roof.cylinder(fx, cy, Z_ROOF + 0.25 + h, Z_ROOF + 0.25 + h + 0.18, 0.38, "rtu_louver", 14)
            roof.cylinder(fx, cy, Z_ROOF + 0.25 + h + 0.18, Z_ROOF + 0.25 + h + 0.22, 0.41, "galv_steel", 14)

    # East column of 4 units (X ≈ 23.5..24.5 in local coords = -273.5 campus X)
    add_3fan_rtu(23.8, 16.0, sx=3.3, sy=1.8, h=1.45)  # Northmost 3-fan RTU
    # Square AHU unit just south of northmost RTU
    roof.box(22.6, 25.4, 10.6, 13.4, Z_ROOF, Z_ROOF + 0.25, "rtu_louver")
    roof.box(22.5, 25.5, 10.5, 13.5, Z_ROOF + 0.25, Z_ROOF + 1.85, "rtu_metal")
    roof.cylinder(23.6, 12.2, Z_ROOF + 1.85, Z_ROOF + 2.05, 0.42, "rtu_louver", 14)
    roof.cylinder(24.7, 11.4, Z_ROOF + 1.85, Z_ROOF + 2.02, 0.32, "rtu_louver", 12)
    add_3fan_rtu(23.8, 7.6, sx=3.3, sy=1.8, h=1.40)   # Center-south 3-fan RTU
    add_3fan_rtu(23.8, 4.1, sx=3.3, sy=1.8, h=1.40)   # Southmost 3-fan RTU

    # Center-south pair of 2 matching 3-fan condensers (X ≈ 16.8 in local coords) + insulated roof piping
    add_3fan_rtu(16.8, 7.4, sx=3.1, sy=1.7, h=1.30)
    add_3fan_rtu(16.8, 4.1, sx=3.1, sy=1.7, h=1.30)
    # Horizontal roof conduit/piping rack running alongside center-south pair
    roof.horiz_cyl_y(19.0, 2.2, 8.6, Z_ROOF + 0.42, 0.08, "galv_steel", 10)
    roof.horiz_cyl_y(19.25, 2.2, 8.6, Z_ROOF + 0.42, 0.08, "galv_steel", 10)
    for py in [2.6, 4.5, 6.5, 8.3]:
        roof.box(18.85, 19.40, py - 0.06, py + 0.06, Z_ROOF, Z_ROOF + 0.38, "rtu_louver")

    # East curved-lobe mechanical cabinet & SE vent hood (indiana_current_ortho_tel.jpg)
    roof.box(28.5, 30.1, 8.8, 11.4, Z_ROOF, Z_ROOF + 1.15, "rtu_metal")
    roof.box(28.45, 28.5, 9.1, 11.1, Z_ROOF + 0.25, Z_ROOF + 0.95, "rtu_louver")
    roof.box(31.2, 32.1, 2.2, 3.2, Z_ROOF, Z_ROOF + 0.85, "galv_steel")

    # West half roof hatches/curbs + 4 round mushroom exhaust fans
    roof.box(4.0, 5.8, 10.6, 13.2, Z_ROOF, Z_ROOF + 0.72, "rtu_metal")
    roof.box(15.2, 17.4, 12.2, 13.4, Z_ROOF, Z_ROOF + 0.52, "rtu_metal")
    for ex, ey, er in [(2.4, 16.5, 0.36), (7.6, 13.8, 0.34), (7.6, 7.6, 0.38), (5.5, 5.4, 0.30)]:
        roof.cylinder(ex, ey, Z_ROOF, Z_ROOF + 0.48, er * 0.65, "galv_steel", 12)
        roof.cylinder(ex, ey, Z_ROOF + 0.48, Z_ROOF + 0.68, er, "rtu_metal", 14)

    # Small NW roof-edge security PTZ camera on mast (directly visible in sv_08!)
    roof.cylinder(0.65, 17.95, Z_ROOF, Z_PARAPET_STD + 0.65, 0.035, "galv_steel", 8)
    roof.box(0.45, 0.85, 17.85, 18.15, Z_PARAPET_STD + 0.55, Z_PARAPET_STD + 0.78, "white_sign")

    for b in (ext, trim, glz, roof):
        b.finalize(coll)


# ---------------------------------------------------------------------------
# 6. Reusable Interior Architectural & Furniture Helpers (Zero Floating / Zero Z-Fight)
# ---------------------------------------------------------------------------
def add_door_opening_x(mb, x0, x1, y_mid, z_floor, wall_t=0.14, mat_wall="drywall", door_w=0.96, door_h=2.16, doors=None, glass_sidelights=None):
    """Interior E-W partition wall with clean door openings & framed wood doors + hardware + cove baseboard (zero coplanar)."""
    doors = doors or []
    glass_sidelights = glass_sidelights or []
    z_bot = z_floor + 0.014
    z_top = (Z_L1_CEIL - 0.005) if z_floor < 1.0 else (Z_L2_CEIL - 0.005)
    ops = [(dx - door_w/2, dx + door_w/2, z_bot, z_floor + door_h) for dx in doors]
    ops += [(gx0, gx1, z_floor + 0.90, z_floor + 2.25) for gx0, gx1 in glass_sidelights]
    add_wall_with_openings_x(mb, x0 + 0.005, x1 - 0.005, y_mid + wall_t/2, y_mid - wall_t/2, z_bot, z_top, ops, mat_wall, mat_wall)
    xs = sorted(set([x0 + 0.005, x1 - 0.005] + [v for dx in doors for v in (dx - door_w/2, dx + door_w/2) if x0 + 0.005 < v < x1 - 0.005]))
    for i in range(len(xs) - 1):
        xa, xb = xs[i], xs[i+1]
        xm = 0.5 * (xa + xb)
        if any(dx - door_w/2 < xm < dx + door_w/2 for dx in doors):
            continue
        mb.box(xa + 0.004, xb - 0.004, y_mid - wall_t/2 - 0.018, y_mid - wall_t/2 - 0.002, z_bot + 0.002, z_floor + 0.11, "baseboard")
        mb.box(xa + 0.004, xb - 0.004, y_mid + wall_t/2 + 0.002, y_mid + wall_t/2 + 0.018, z_bot + 0.002, z_floor + 0.11, "baseboard")
    for dx in doors:
        da, db = dx - door_w/2 + 0.004, dx + door_w/2 - 0.004
        mb.box(da, db, y_mid - wall_t/2 - 0.015, y_mid + wall_t/2 + 0.015, z_floor + door_h - 0.05, z_floor + door_h - 0.004, "bronze_frame")
        mb.box(da, da + 0.042, y_mid - wall_t/2 - 0.015, y_mid + wall_t/2 + 0.015, z_bot, z_floor + door_h - 0.054, "bronze_frame")
        mb.box(db - 0.042, db, y_mid - wall_t/2 - 0.015, y_mid + wall_t/2 + 0.015, z_bot, z_floor + door_h - 0.054, "bronze_frame")
        mb.box(da + 0.046, db - 0.046, y_mid - 0.022, y_mid + 0.022, z_bot + 0.004, z_floor + door_h - 0.056, "wood_oak")
        mb.box(da + 0.07, db - 0.07, y_mid - 0.028, y_mid - 0.024, z_bot + 0.02, z_floor + 0.24, "stainless")
        mb.box(da + 0.07, db - 0.07, y_mid + 0.024, y_mid + 0.028, z_bot + 0.02, z_floor + 0.24, "stainless")
        mb.box(db - 0.18, db - 0.08, y_mid - 0.065, y_mid + 0.065, z_floor + 0.96, z_floor + 0.99, "stainless")
    for gx0, gx1 in glass_sidelights:
        ga, gb = gx0 + 0.004, gx1 - 0.004
        mb.box(ga, gb, y_mid - wall_t/2 - 0.01, y_mid + wall_t/2 + 0.01, z_floor + 0.904, z_floor + 0.95, "bronze_frame")
        mb.box(ga, gb, y_mid - wall_t/2 - 0.01, y_mid + wall_t/2 + 0.01, z_floor + 2.20, z_floor + 2.246, "bronze_frame")
        mb.box(ga, ga + 0.042, y_mid - wall_t/2 - 0.01, y_mid + wall_t/2 + 0.01, z_floor + 0.954, z_floor + 2.196, "bronze_frame")
        mb.box(gb - 0.042, gb, y_mid - wall_t/2 - 0.01, y_mid + wall_t/2 + 0.01, z_floor + 0.954, z_floor + 2.196, "bronze_frame")
        mb.box(ga + 0.046, gb - 0.046, y_mid - 0.008, y_mid + 0.008, z_floor + 0.954, z_floor + 2.196, "glass_int")

def add_door_opening_y(mb, y0, y1, x_mid, z_floor, wall_t=0.14, mat_wall="drywall", door_w=0.96, door_h=2.16, doors=None, open_passages=None):
    """Interior N-S partition wall with door openings or open cased passages + cove baseboard (zero coplanar)."""
    doors = doors or []
    open_passages = open_passages or []
    z_bot = z_floor + 0.014
    z_top = (Z_L1_CEIL - 0.005) if z_floor < 1.0 else (Z_L2_CEIL - 0.005)
    ops = [(dy - door_w/2, dy + door_w/2, z_bot, z_floor + door_h) for dy in doors]
    ops += [(pa, pb, z_bot, z_floor + ph) for pa, pb, ph in open_passages]
    add_wall_with_openings_y(mb, y0 + 0.08, y1 - 0.08, x_mid - wall_t/2, x_mid + wall_t/2, z_bot, z_top, ops, mat_wall, mat_wall)
    all_cuts = [(dy - door_w/2, dy + door_w/2) for dy in doors] + [(pa, pb) for pa, pb, _ in open_passages]
    ys = sorted(set([y0 + 0.08, y1 - 0.08] + [v for ca, cb in all_cuts for v in (ca, cb) if y0 + 0.08 < v < y1 - 0.08]))
    for i in range(len(ys) - 1):
        ya, yb = ys[i], ys[i+1]
        ym = 0.5 * (ya + yb)
        if any(ca < ym < cb for ca, cb in all_cuts):
            continue
        mb.box(x_mid - wall_t/2 - 0.018, x_mid - wall_t/2 - 0.002, ya + 0.004, yb - 0.004, z_bot + 0.002, z_floor + 0.11, "baseboard")
        mb.box(x_mid + wall_t/2 + 0.002, x_mid + wall_t/2 + 0.018, ya + 0.004, yb - 0.004, z_bot + 0.002, z_floor + 0.11, "baseboard")
    for dy in doors:
        da, db = dy - door_w/2 + 0.004, dy + door_w/2 - 0.004
        mb.box(x_mid - wall_t/2 - 0.015, x_mid + wall_t/2 + 0.015, da, db, z_floor + door_h - 0.05, z_floor + door_h - 0.004, "bronze_frame")
        mb.box(x_mid - wall_t/2 - 0.015, x_mid + wall_t/2 + 0.015, da, da + 0.042, z_bot, z_floor + door_h - 0.054, "bronze_frame")
        mb.box(x_mid - wall_t/2 - 0.015, x_mid + wall_t/2 + 0.015, db - 0.042, db, z_bot, z_floor + door_h - 0.054, "bronze_frame")
        mb.box(x_mid - 0.022, x_mid + 0.022, da + 0.046, db - 0.046, z_bot + 0.004, z_floor + door_h - 0.056, "wood_oak")
        mb.box(x_mid - 0.065, x_mid + 0.065, db - 0.18, db - 0.08, z_floor + 0.96, z_floor + 0.99, "stainless")

def add_troffer_grid(mb, xs, ys, z_ceil, diffusers=None):
    """Framed 2x2 LED troffers & 4-way HVAC diffusers anchored cleanly to the ACT ceiling."""
    for cx in xs:
        for cy in ys:
            mb.box(cx - 0.31, cx + 0.31, cy - 0.31, cy + 0.31, z_ceil - 0.022, z_ceil, "stainless")
            mb.box(cx - 0.27, cx + 0.27, cy - 0.27, cy + 0.27, z_ceil - 0.026, z_ceil - 0.022, "led_troffer")
    for dx, dy in (diffusers or []):
        mb.box(dx - 0.28, dx + 0.28, dy - 0.28, dy + 0.28, z_ceil - 0.018, z_ceil, "white_sign")
        mb.box(dx - 0.20, dx + 0.20, dy - 0.20, dy + 0.20, z_ceil - 0.024, z_ceil - 0.018, "rtu_louver")
        mb.box(dx - 0.12, dx + 0.12, dy - 0.12, dy + 0.12, z_ceil - 0.028, z_ceil - 0.024, "white_sign")

def add_swivel_chair(mb, cx, cy, z_fl, facing="N", mat_seat="fabric_chair"):
    """Contoured 5-star ergonomic office/executive swivel chair (clean non-overlapping 5-star hub)."""
    # Central pneumatic column & 5-sided wheel hub
    mb.cylinder(cx, cy, z_fl + 0.055, z_fl + 0.43, 0.028, "rack_black", 10)
    mb.cylinder(cx, cy, z_fl + 0.042, z_fl + 0.082, 0.052, "rack_black", 10)
    for k in range(5):
        ang = math.radians(k * 72 + 18)
        ca, sa = math.cos(ang), math.sin(ang)
        # Clean non-overlapping radial spoke starting at r=0.055 out to r=0.28
        sx, sy = cx + 0.165 * ca, cy + 0.165 * sa
        ex, ey = cx + 0.275 * ca, cy + 0.275 * sa
        mb.cylinder(sx, sy, z_fl + 0.048, z_fl + 0.072, 0.022, "rack_black", 6)
        mb.cylinder(ex, ey, z_fl + 0.005, z_fl + 0.055, 0.024, "rack_black", 8)
    # Contoured seat cushion
    mb.box(cx - 0.24, cx + 0.24, cy - 0.23, cy + 0.23, z_fl + 0.43, z_fl + 0.49, mat_seat)
    # Armrests & contoured mesh backrest oriented by facing ('N','S','E','W')
    if facing == "N":
        mb.box(cx - 0.22, cx + 0.22, cy - 0.24, cy - 0.18, z_fl + 0.50, z_fl + 0.98, mat_seat)
        mb.box(cx - 0.26, cx - 0.22, cy - 0.18, cy + 0.14, z_fl + 0.62, z_fl + 0.66, "rack_black")
        mb.box(cx + 0.22, cx + 0.26, cy - 0.18, cy + 0.14, z_fl + 0.62, z_fl + 0.66, "rack_black")
        for sx in (cx - 0.24, cx + 0.24):
            mb.box(sx - 0.018, sx + 0.018, cy - 0.04, cy + 0.04, z_fl + 0.48, z_fl + 0.62, "rack_black")
    elif facing == "S":
        mb.box(cx - 0.22, cx + 0.22, cy + 0.18, cy + 0.24, z_fl + 0.50, z_fl + 0.98, mat_seat)
        mb.box(cx - 0.26, cx - 0.22, cy - 0.14, cy + 0.18, z_fl + 0.62, z_fl + 0.66, "rack_black")
        mb.box(cx + 0.22, cx + 0.26, cy - 0.14, cy + 0.18, z_fl + 0.62, z_fl + 0.66, "rack_black")
        for sx in (cx - 0.24, cx + 0.24):
            mb.box(sx - 0.018, sx + 0.018, cy - 0.04, cy + 0.04, z_fl + 0.48, z_fl + 0.62, "rack_black")
    elif facing == "E":
        mb.box(cx - 0.24, cx - 0.18, cy - 0.22, cy + 0.22, z_fl + 0.50, z_fl + 0.98, mat_seat)
        mb.box(cx - 0.18, cx + 0.14, cy - 0.26, cy - 0.22, z_fl + 0.62, z_fl + 0.66, "rack_black")
        mb.box(cx - 0.18, cx + 0.14, cy + 0.22, cy + 0.26, z_fl + 0.62, z_fl + 0.66, "rack_black")
        for sy in (cy - 0.24, cy + 0.24):
            mb.box(cx - 0.04, cx + 0.04, sy - 0.018, sy + 0.018, z_fl + 0.48, z_fl + 0.62, "rack_black")
    else: # W
        mb.box(cx + 0.18, cx + 0.24, cy - 0.22, cy + 0.22, z_fl + 0.50, z_fl + 0.98, mat_seat)
        mb.box(cx - 0.14, cx + 0.18, cy - 0.26, cy - 0.22, z_fl + 0.62, z_fl + 0.66, "rack_black")
        mb.box(cx - 0.14, cx + 0.18, cy + 0.22, cy + 0.26, z_fl + 0.62, z_fl + 0.66, "rack_black")
        for sy in (cy - 0.24, cy + 0.24):
            mb.box(cx - 0.04, cx + 0.04, sy - 0.018, sy + 0.018, z_fl + 0.48, z_fl + 0.62, "rack_black")

def add_workstation_desk(mb, cx, cy, z_fl, w=1.65, d=0.78, facing="S", dual_mon=True, screen_mat="noc_screen_1", mat_top="wood_oak"):
    """Desk with steel legs, modesty panel, dual glowing monitors, keyboard & mouse."""
    # Desktop
    mb.box(cx - w/2, cx + w/2, cy - d/2, cy + d/2, z_fl + 0.72, z_fl + 0.76, mat_top)
    # 4 legs + drawer pedestal
    for lx in (cx - w/2 + 0.05, cx + w/2 - 0.05):
        for ly in (cy - d/2 + 0.05, cy + d/2 - 0.05):
            mb.box(lx - 0.025, lx + 0.025, ly - 0.025, ly + 0.025, z_fl + 0.005, z_fl + 0.72, "rack_black")
    mb.box(cx + w/2 - 0.42, cx + w/2 - 0.04, cy - d/2 + 0.06, cy + d/2 - 0.06, z_fl + 0.04, z_fl + 0.72, "rack_face")
    # Monitors & keyboard
    if facing in ("S", "N"):
        my = cy - d/2 + 0.16 if facing == "S" else cy + d/2 - 0.16
        ky = cy + 0.14 if facing == "S" else cy - 0.14
        ms = [-0.28, 0.28] if dual_mon else [0.0]
        for mo in ms:
            mb.box(cx + mo - 0.06, cx + mo + 0.06, my - 0.05, my + 0.05, z_fl + 0.76, z_fl + 0.78, "rack_black")
            mb.box(cx + mo - 0.02, cx + mo + 0.02, my - 0.02, my + 0.02, z_fl + 0.78, z_fl + 0.90, "rack_black")
            mb.box(cx + mo - 0.25, cx + mo + 0.25, my - 0.02, my + 0.02, z_fl + 0.88, z_fl + 1.20, "rack_black")
            sy_scr = (my + 0.02, my + 0.026) if facing == "S" else (my - 0.026, my - 0.02)
            mb.box(cx + mo - 0.23, cx + mo + 0.23, sy_scr[0], sy_scr[1], z_fl + 0.90, z_fl + 1.18, screen_mat)
        mb.box(cx - 0.22, cx + 0.18, ky - 0.07, ky + 0.07, z_fl + 0.76, z_fl + 0.785, "rack_black")
        mb.box(cx + 0.24, cx + 0.31, ky - 0.05, ky + 0.05, z_fl + 0.76, z_fl + 0.785, "rack_black")
    else:
        mx = cx + d/2 - 0.16 if facing == "E" else cx - d/2 + 0.16
        kx = cx - 0.14 if facing == "E" else cx + 0.14
        ms = [-0.28, 0.28] if dual_mon else [0.0]
        for mo in ms:
            mb.box(mx - 0.05, mx + 0.05, cy + mo - 0.06, cy + mo + 0.06, z_fl + 0.76, z_fl + 0.78, "rack_black")
            mb.box(mx - 0.02, mx + 0.02, cy + mo - 0.02, cy + mo + 0.02, z_fl + 0.78, z_fl + 0.90, "rack_black")
            mb.box(mx - 0.02, mx + 0.02, cy + mo - 0.25, cy + mo + 0.25, z_fl + 0.88, z_fl + 1.20, "rack_black")
            sx_scr = (mx - 0.026, mx - 0.02) if facing == "E" else (mx + 0.02, mx + 0.026)
            mb.box(sx_scr[0], sx_scr[1], cy + mo - 0.23, cy + mo + 0.23, z_fl + 0.90, z_fl + 1.18, screen_mat)
        mb.box(kx - 0.07, kx + 0.07, cy - 0.20, cy + 0.16, z_fl + 0.76, z_fl + 0.785, "rack_black")

def add_bookcase(mb, x0, x1, y0, y1, z_fl, h=1.85, facing="S"):
    """Tall wooden bookcase populated with slim varied technical binders/manuals."""
    mb.box(x0, x1, y0, y1, z_fl + 0.005, z_fl + 0.06, "wood_walnut")
    mb.box(x0, x1, y0, y1, z_fl + h - 0.04, z_fl + h, "wood_walnut")
    # Back & sides
    if facing in ("S", "N"):
        yb = (y1 - 0.03, y1) if facing == "S" else (y0, y0 + 0.03)
        mb.box(x0, x1, yb[0], yb[1], z_fl + 0.06, z_fl + h - 0.04, "wood_walnut")
        mb.box(x0, x0 + 0.03, y0, y1, z_fl + 0.06, z_fl + h - 0.04, "wood_walnut")
        mb.box(x1 - 0.03, x1, y0, y1, z_fl + 0.06, z_fl + h - 0.04, "wood_walnut")
        book_mats = ["book_navy", "book_gold", "book_burgundy", "rack_face", "book_navy"]
        for s in range(4):
            zs = z_fl + 0.06 + s * 0.42
            if s > 0:
                mb.box(x0 + 0.03, x1 - 0.03, y0 + 0.02, y1 - 0.02, zs - 0.025, zs, "wood_walnut")
            bx = x0 + 0.07
            idx = s * 3
            while bx < x1 - 0.12:
                bw = 0.035 + 0.015 * (idx % 3)
                bh = 0.24 + 0.04 * (idx % 3)
                mb.box(bx, bx + bw, y0 + 0.05, y1 - 0.05, zs, zs + bh, book_mats[idx % len(book_mats)])
                bx += bw + 0.012
                idx += 1
    else:
        xb = (x0, x0 + 0.03) if facing == "E" else (x1 - 0.03, x1)
        mb.box(xb[0], xb[1], y0, y1, z_fl + 0.06, z_fl + h - 0.04, "wood_walnut")
        mb.box(x0, x1, y0, y0 + 0.03, z_fl + 0.06, z_fl + h - 0.04, "wood_walnut")
        mb.box(x0, x1, y1 - 0.03, y1, z_fl + 0.06, z_fl + h - 0.04, "wood_walnut")
        book_mats = ["book_navy", "book_gold", "book_burgundy", "rack_face"]
        for s in range(4):
            zs = z_fl + 0.06 + s * 0.42
            if s > 0:
                mb.box(x0 + 0.02, x1 - 0.02, y0 + 0.03, y1 - 0.03, zs - 0.025, zs, "wood_walnut")
            by = y0 + 0.07
            idx = s * 2
            while by < y1 - 0.12:
                bw = 0.038 + 0.012 * (idx % 3)
                bh = 0.25 + 0.035 * (idx % 3)
                mb.box(x0 + 0.05, x1 - 0.05, by, by + bw, zs, zs + bh, book_mats[idx % len(book_mats)])
                by += bw + 0.012
                idx += 1

def add_server_rack_42u(mb, cx, cy, z_fl, facing="N", seed=0):
    """Detailed 42U Telecom Switch / Server Rack (0.76m W x 1.02m D x 2.15m H) with chassis & glowing status LEDs."""
    rw, rd, rh = 0.76, 1.02, 2.15
    # Outer cabinet frame
    mb.box(cx - rw/2, cx + rw/2, cy - rd/2, cy + rd/2, z_fl + 0.005, z_fl + 0.08, "rack_black")
    mb.box(cx - rw/2, cx + rw/2, cy - rd/2, cy + rd/2, z_fl + rh - 0.06, z_fl + rh, "rack_black")
    mb.box(cx - rw/2, cx - rw/2 + 0.04, cy - rd/2, cy + rd/2, z_fl + 0.08, z_fl + rh - 0.06, "rack_black")
    mb.box(cx + rw/2 - 0.04, cx + rw/2, cy - rd/2, cy + rd/2, z_fl + 0.08, z_fl + rh - 0.06, "rack_black")
    # Recessed interior core chassis block
    mb.box(cx - rw/2 + 0.04, cx + rw/2 - 0.04, cy - rd/2 + 0.06, cy + rd/2 - 0.06, z_fl + 0.08, z_fl + rh - 0.06, "rack_face")
    # Populated 2U/4U front blades, blue patch cable management bars & emissive status LEDs
    yf = cy + rd/2 - 0.05 if facing == "N" else cy - rd/2 + 0.05
    y_led = (yf + 0.005, yf + 0.022) if facing == "N" else (yf - 0.022, yf - 0.005)
    y_blk = (yf - 0.01, yf + 0.012) if facing == "N" else (yf - 0.012, yf + 0.01)
    led_mats = ["led_green", "led_cyan", "led_green", "led_amber", "led_green"]
    for u in range(11):
        zu = z_fl + 0.16 + u * 0.175
        mb.box(cx - rw/2 + 0.06, cx + rw/2 - 0.06, y_blk[0], y_blk[1], zu, zu + 0.135, "rack_black" if u % 2 == 0 else "rack_face")
        # Blue fiber patch jumper bundle on patch-panel tiers
        if (u + seed) % 3 == 0:
            mb.box(cx - 0.24, cx + 0.22, y_led[0], y_led[1], zu + 0.04, zu + 0.09, "cable_blue")
        # Glowing status LED indicators
        for li in range(3):
            lx_l = cx - 0.26 + li * 0.055
            mb.box(lx_l, lx_l + 0.022, y_led[0], y_led[1], zu + 0.05, zu + 0.075, led_mats[(u + li + seed) % len(led_mats)])

# ---------------------------------------------------------------------------
# 7. Build Complete Walkable Multi-Level Interior (Level 1 + Level 2 + Stairs)
# ---------------------------------------------------------------------------
def build_interior(M, coll):
    struct = MeshBuilder("TEL_Interior_Structure_Floors_Ceilings", M)
    stairs = MeshBuilder("TEL_Interior_Staircases_Guardrails", M)
    furn = MeshBuilder("TEL_Interior_Furniture_Fixtures", M)
    telecom = MeshBuilder("TEL_Interior_NOC_And_SwitchVault", M)

    # --- A. STRUCTURAL SLABS (L1 Base Slab + L2 Floor Slab with NE & SW Stair Cutouts) ---
    # L1 ground slab covering full interior polygon (Z = 0.00..0.005 structural subfloor)
    inner_poly = [
        (WALL_T, WALL_T),
        (3.540, WALL_T),
        (3.540, 0.076 + WALL_T),
        (29.281 + WALL_T, 0.076 + WALL_T),
        (29.281 + WALL_T, -0.966 + WALL_T),
        (33.44 - WALL_T, -0.966 + WALL_T),
        (33.44 - WALL_T, 2.91),
    ]
    for k in range(1, 18):
        ang = -1.10 + (43.29 - (-1.10)) * k / 18.0
        inner_poly.append(arc_pt(ang, -WALL_T))
    inner_poly.extend([
        (22.326, 18.505 - WALL_T),
        (7.439, 18.505 - WALL_T),
        (WALL_T, 18.505 - WALL_T),
    ])
    struct.prism_poly(inner_poly, 0.003, 0.006, "concrete", mat_top="concrete", mat_bot="concrete")

    # L2 structural slab (Z_L2_SLAB_BOT=3.97 .. Z_L2=4.27) split cleanly around:
    #   1) NE Glass Stair Tower cutout (lx > 27.60, ly > 12.60)
    #   2) SW Egress Stairwell cutout (lx = 0.38..3.50, ly = 0.38..4.55)
    # L2 structural slab (Z_L2_SLAB_BOT=3.97 .. Z_L2=4.27) split cleanly into STRICTLY CONVEX parts around:
    #   1) NE Glass Stair Tower cutout (lx > 27.60, ly > 12.60)
    #   2) SW Egress Stairwell cutout (lx = 1.72..4.95, ly = 0.46..4.55 — safely east of SW exterior alcove x=0.38..1.65!)
    # Main west-to-east body (ly = 4.55..18.125, lx = 0.38..27.58)
    struct.box(WALL_T, 27.58, 4.55, 18.125, Z_L2_SLAB_BOT, Z_L2, "concrete", face_mats={"top": "carpet_office", "bottom": "drywall_vault"})
    # SW alcove ceiling slab above exterior covered porch (lx = 0.38..1.72, ly = 0.40..4.545)
    struct.box(WALL_T, 1.72, 0.40, 4.545, Z_L2_SLAB_BOT, Z_L2, "concrete", face_mats={"top": "carpet_office", "bottom": "drywall"})
    # South body east of SW stair cutout (lx = 4.95..27.58, ly = 0.456..4.545)
    struct.box(4.95, 27.58, 0.456, 4.545, Z_L2_SLAB_BOT, Z_L2, "concrete", face_mats={"top": "carpet_office", "bottom": "drywall_vault"})
    # SE Bay convex L2 slab & ACT ceilings (strictly inside SE brick walls!)
    struct.box(29.68, 33.44 - WALL_T - 0.02, -0.966 + WALL_T + 0.01, 0.456, Z_L2_SLAB_BOT, Z_L2, "concrete", face_mats={"top": "carpet_office", "bottom": "drywall"})
    struct.box(29.68, 33.44 - WALL_T - 0.03, -0.966 + WALL_T + 0.02, 0.456, Z_L1_CEIL, Z_L1_CEIL + 0.04, "act_ceil")
    struct.box(29.68, 33.44 - WALL_T - 0.03, -0.966 + WALL_T + 0.02, 0.456, Z_L2_CEIL, Z_L2_CEIL + 0.04, "act_ceil")
    # Convex East curved lobe (ly = 0.46..12.58, lx = 27.60 .. arc_inner) — 100% CONVEX so ZERO chord poke-out!
    east_l2_poly = [
        (27.60, 0.46),
        (33.44 - WALL_T - 0.02, 0.46),
        (33.44 - WALL_T - 0.02, 2.91),
    ]
    for k in range(1, 13):
        ang = -1.10 + (23.5 - (-1.10)) * k / 13.0
        east_l2_poly.append(arc_pt(ang, -WALL_T - 0.03))
    east_l2_poly.append((27.60, 12.58))
    struct.prism_poly(east_l2_poly, Z_L2_SLAB_BOT, Z_L2, "concrete", mat_top="terrazzo", mat_bot="drywall")
    # Convex East L1 ACT Ceiling Polygon (strictly inside outer curved wall!)
    east_ceil_l1_poly = [
        (25.42, 0.46),
        (33.44 - WALL_T - 0.03, 0.46),
        (33.44 - WALL_T - 0.03, 2.91),
    ]
    for k in range(1, 10):
        ang = -1.10 + (14.2 - (-1.10)) * k / 10.0
        east_ceil_l1_poly.append(arc_pt(ang, -WALL_T - 0.04))
    east_ceil_l1_poly.extend([(30.18, 9.10), (30.18, 12.56), (25.42, 12.56)])
    # Small L2 landing bridge west of SW stairwell? SW stair arrives at ly=4.55 onto main L2 slab!

    # --- B. SIGNATURE NE GLASS CURTAIN-WALL TEAL STEEL SWITCHBACK STAIRCASE (sv_01, sv_02, sv_03!) ---
    # Located inside NE Glass Stair Tower: lx = 27.95..31.18, ly = 12.65..17.65, Z = 0.00 -> 4.27
    # Flight 1 (East side, lx = 29.62..31.08): climbs SOUTH->NORTH from ly=12.90 (Z=0.00) to ly=16.26 (Z=2.135)
    # Mid-Landing: lx = 27.95..31.18, ly = 16.26..17.68, Z = 1.92..2.135 (iconic thick teal-green fascia!)
    # Flight 2 (West side, lx = 27.98..29.44): climbs NORTH->SOUTH from ly=16.26 (Z=2.135) to ly=12.90 (Z=4.27)
    n_steps = 12
    rise = (Z_L2 / 2.0) / n_steps # 0.1779 m
    run = (16.26 - 12.90) / n_steps # 0.280 m
    # Teal steel channel stringers for Flight 1 (East run)
    for sx in (29.56, 31.08):
        stairs.sloped_prism_y(sx, sx + 0.06, 12.90, 0.00, 0.28, 16.26, Z_L2/2.0 - 0.22, Z_L2/2.0 + 0.06, "teal_steel")
    # Flight 1 concrete-filled treads + dark rubber anti-slip nosings
    for s in range(n_steps):
        ys0 = 12.90 + s * run
        zs = (s + 1) * rise
        stairs.box(29.62, 31.08, ys0, ys0 + run + 0.02, zs - 0.06, zs, "terrazzo")
        stairs.box(29.62, 31.08, ys0, ys0 + 0.045, zs, zs + 0.008, "rubber_nosing")
    # Mid-Landing slab with iconic bold teal-green painted steel fascia beam (clearly visible in sv_01/02/03!)
    stairs.box(27.95, 31.18, 16.26, 17.68, Z_L2/2.0 - 0.24, Z_L2/2.0, "teal_steel", face_mats={"top": "terrazzo"})
    # Two vertical teal steel support columns anchoring mid-landing cleanly ON TOP of tower plinth (zero Z=0 coplanar!)
    stairs.box(28.00, 28.14, 17.50, 17.64, 0.064, Z_L2/2.0 - 0.24, "teal_steel")
    stairs.box(31.00, 31.14, 17.50, 17.64, 0.064, Z_L2/2.0 - 0.24, "teal_steel")
    # Teal steel channel stringers for Flight 2 (West run)
    for sx in (27.95, 29.44):
        stairs.sloped_prism_y(sx, sx + 0.06, 16.26, Z_L2/2.0 - 0.22, Z_L2/2.0 + 0.06, 12.90, Z_L2 - 0.24, Z_L2 + 0.04, "teal_steel")
    for s in range(n_steps):
        ys1 = 16.26 - s * run
        zs = Z_L2/2.0 + (s + 1) * rise
        stairs.box(28.01, 29.44, ys1 - run - 0.02, ys1, zs - 0.06, zs, "terrazzo")
        stairs.box(28.01, 29.44, ys1 - 0.045, ys1, zs, zs + 0.008, "rubber_nosing")
    # L2 Arrival teal fascia beam bridging cleanly to L2 slab at ly=12.60..12.90
    stairs.box(27.60, 31.18, 12.60, 12.90, Z_L2 - 0.28, Z_L2, "teal_steel", face_mats={"top": "terrazzo"})

    # Code-compliant 1.07 m stainless steel guardrails, continuous handrails & dense vertical pickets!
    rail_h = 1.07
    # Flight 1 inner & outer guardrails
    for rx in (29.59, 31.11):
        stairs.sloped_prism_y(rx - 0.02, rx + 0.02, 12.90, rail_h - 0.04, rail_h, 16.26, Z_L2/2.0 + rail_h - 0.04, Z_L2/2.0 + rail_h, "stainless")
        for p in range(22):
            yp = 12.96 + (16.20 - 12.96) * p / 21.0
            zp = (yp - 12.90) / (16.26 - 12.90) * (Z_L2 / 2.0)
            stairs.box(rx - 0.01, rx + 0.01, yp - 0.01, yp + 0.01, zp + 0.02, zp + rail_h - 0.04, "stainless")
    # Mid-landing perimeter guardrail (along North & East glass edges)
    stairs.box(27.96, 31.14, 17.58, 17.63, Z_L2/2.0 + rail_h - 0.04, Z_L2/2.0 + rail_h, "stainless")
    for p in range(22):
        xp = 28.00 + (31.10 - 28.00) * p / 21.0
        stairs.box(xp - 0.01, xp + 0.01, 17.595, 17.615, Z_L2/2.0, Z_L2/2.0 + rail_h - 0.04, "stainless")
    stairs.box(31.09, 31.14, 16.26, 17.63, Z_L2/2.0 + rail_h - 0.04, Z_L2/2.0 + rail_h, "stainless")
    for p in range(10):
        yp = 16.32 + (17.58 - 16.32) * p / 9.0
        stairs.box(31.105, 31.125, yp - 0.01, yp + 0.01, Z_L2/2.0, Z_L2/2.0 + rail_h - 0.04, "stainless")
    # Flight 2 inner & outer guardrails
    for rx in (27.98, 29.47):
        stairs.sloped_prism_y(rx - 0.02, rx + 0.02, 16.26, Z_L2/2.0 + rail_h - 0.04, Z_L2/2.0 + rail_h, 12.90, Z_L2 + rail_h - 0.04, Z_L2 + rail_h, "stainless")
        for p in range(22):
            yp = 16.20 - (16.20 - 12.96) * p / 21.0
            zp = Z_L2/2.0 + (16.26 - yp) / (16.26 - 12.90) * (Z_L2 / 2.0)
            stairs.box(rx - 0.01, rx + 0.01, yp - 0.01, yp + 0.01, zp + 0.02, zp + rail_h - 0.04, "stainless")
    # L2 Open stairwell balcony edge guardrail (east of Flight 2 arrival, lx=29.47..31.15 at ly=12.66)
    stairs.box(29.47, 31.15, 12.64, 12.69, Z_L2 + rail_h - 0.04, Z_L2 + rail_h, "stainless")
    for p in range(14):
        xp = 29.50 + (31.12 - 29.50) * p / 13.0
        stairs.box(xp - 0.01, xp + 0.01, 12.655, 12.675, Z_L2, Z_L2 + rail_h - 0.04, "stainless")
    # Stair tower ceiling linear LED fixtures anchored directly to tower roof underside (Z = 8.64)
    for sy_l in [14.1, 16.2]:
        stairs.box(28.5, 30.8, sy_l - 0.12, sy_l + 0.12, 8.60, 8.66, "stainless")
        stairs.box(28.56, 30.74, sy_l - 0.08, sy_l + 0.08, 8.58, 8.60, "led_linear")

    # --- C. SECONDARY SW EGRESS STAIRWELL (lx = 1.75..4.90, ly = 0.48..4.55 — safely east of SW exterior alcove!) ---
    sw_n = 12
    sw_rise = (Z_L2 / 2.0) / sw_n
    sw_run = 0.255
    # Flight 1 (East run, lx=3.45..4.82): climbs NORTH->SOUTH from ly=4.30 (Z=0.00) to ly=1.24 (Z=2.135)
    for s in range(sw_n):
        ya = 4.30 - (s + 1) * sw_run
        zs = (s + 1) * sw_rise
        stairs.box(3.45, 4.82, ya, ya + sw_run + 0.02, zs - 0.10, zs, "concrete")
        stairs.box(3.45, 4.82, ya + sw_run - 0.04, ya + sw_run, zs, zs + 0.008, "rubber_nosing")
    # SW Mid-landing (lx=1.80..4.82, ly=0.48..1.24, Z=2.135)
    stairs.box(1.80, 4.82, 0.48, 1.24, Z_L2/2.0 - 0.16, Z_L2/2.0, "concrete")
    # Flight 2 (West run, lx=1.80..3.25): climbs SOUTH->NORTH from ly=1.24 (Z=2.135) to ly=4.30 (Z=4.27)
    for s in range(sw_n):
        ya = 1.24 + s * sw_run
        zs = Z_L2/2.0 + (s + 1) * sw_rise
        stairs.box(1.80, 3.25, ya, ya + sw_run + 0.02, zs - 0.10, zs, "concrete")
        stairs.box(1.80, 3.25, ya, ya + 0.04, zs, zs + 0.008, "rubber_nosing")
    # SW Stair guardrails (center well & L2 open edge)
    stairs.sloped_prism_y(3.34, 3.38, 4.30, rail_h - 0.04, rail_h, 1.24, Z_L2/2.0 + rail_h - 0.04, Z_L2/2.0 + rail_h, "stainless")
    stairs.sloped_prism_y(3.26, 3.30, 1.24, Z_L2/2.0 + rail_h - 0.04, Z_L2/2.0 + rail_h, 4.30, Z_L2 + rail_h - 0.04, Z_L2 + rail_h, "stainless")
    for p in range(18):
        yp = 1.30 + (4.24 - 1.30) * p / 17.0
        z1 = (4.30 - yp) / (4.30 - 1.24) * (Z_L2 / 2.0)
        z2 = Z_L2/2.0 + (yp - 1.24) / (4.30 - 1.24) * (Z_L2 / 2.0)
        stairs.box(3.35, 3.37, yp - 0.01, yp + 0.01, z1, z1 + rail_h - 0.04, "stainless")
        stairs.box(3.27, 3.29, yp - 0.01, yp + 0.01, z2, z2 + rail_h - 0.04, "stainless")
    # L2 safety guardrail across east open flight edge (lx=3.32..4.88 at ly=4.52) AND west gallery edge (lx=1.74, ly=0.50..4.52)
    stairs.box(3.32, 4.88, 4.50, 4.54, Z_L2 + rail_h - 0.04, Z_L2 + rail_h, "stainless")
    for p in range(12):
        xp = 3.35 + (4.84 - 3.35) * p / 11.0
        stairs.box(xp - 0.01, xp + 0.01, 4.51, 4.53, Z_L2, Z_L2 + rail_h - 0.04, "stainless")
    stairs.box(1.72, 1.76, 0.50, 4.52, Z_L2 + rail_h - 0.04, Z_L2 + rail_h, "stainless")
    for p in range(22):
        yp = 0.55 + (4.48 - 0.55) * p / 21.0
        stairs.box(1.73, 1.75, yp - 0.01, yp + 0.01, Z_L2, Z_L2 + rail_h - 0.04, "stainless")
    # SW stairwell ceiling light (at Z = 7.42)
    stairs.box(2.55, 4.05, 2.00, 2.24, Z_L2_CEIL - 0.04, Z_L2_CEIL, "stainless")
    stairs.box(2.61, 3.99, 2.04, 2.20, Z_L2_CEIL - 0.055, Z_L2_CEIL - 0.04, "led_linear")

    # =========================================================================
    # LEVEL 1 INTERIOR ROOMS (Z = 0.00..3.20 / 3.97)
    # =========================================================================
    # Floor finish zones (100% strictly non-overlapping in XY & inside exterior walls!)
    struct.box(25.42, 30.16, 4.96, 12.56, 0.008, 0.014, "terrazzo", face_mats={"bottom": None})      # East Main Lobby
    struct.box(23.52, 25.42, 8.67, 12.56, 0.008, 0.014, "terrazzo", face_mats={"bottom": None})      # Lobby-to-Corridor transition
    struct.box(30.18, 32.30, 4.96, 8.70, 0.008, 0.014, "terrazzo", face_mats={"bottom": None})       # Curved Lobby Lounge
    struct.box(29.00, 30.14, 9.25, 11.05, 0.016, 0.022, "walkoff_mat", face_mats={"bottom": None})   # Walk-Off Mat
    struct.box(25.42, 29.66, 0.48, 4.93, 0.008, 0.014, "carpet_office", face_mats={"bottom": None})  # SE Suite (main zone)
    struct.box(29.66, 33.00, -0.55, 4.93, 0.008, 0.014, "carpet_office", face_mats={"bottom": None}) # SE Suite (projecting bay)
    struct.box(7.46, 23.48, 10.67, 18.08, 0.008, 0.014, "carpet_noc", face_mats={"bottom": None})
    struct.box(5.42, 23.48, 8.67, 10.63, 0.008, 0.014, "terrazzo", face_mats={"bottom": None})
    struct.box(5.42, 25.38, 0.48, 8.63, 0.008, 0.014, "raised_floor", face_mats={"bottom": None})
    struct.box(0.40, 7.43, 10.67, 18.08, 0.008, 0.014, "ceramic_floor", face_mats={"bottom": None})
    struct.box(0.40, 5.38, 4.57, 10.63, 0.008, 0.014, "concrete", face_mats={"bottom": None})

    # L1 Ceilings (ACT at Z_L1_CEIL=3.20; curved polygon on East lobe so NOTHING pokes out!)
    struct.box(0.40, 25.40, 8.65, 18.10, Z_L1_CEIL, Z_L1_CEIL + 0.04, "act_ceil")
    struct.prism_poly(east_ceil_l1_poly, Z_L1_CEIL, Z_L1_CEIL + 0.04, "act_ceil", mat_top="act_ceil", mat_bot="act_ceil")
    struct.box(0.40, 5.38, 4.57, 8.63, Z_L1_CEIL, Z_L1_CEIL + 0.04, "act_ceil")

    # L1 Interior Partition Walls (clean, aligned, zero blocked exterior windows!)
    # North corridor wall (ly = 10.65, lx = 0.40..23.50): solid wall behind NOC Video Wall (12.0..19.6), clean observation window east (20.1..22.8)!
    add_door_opening_x(struct, 0.40, 23.50, 10.65, 0.00, doors=[2.2, 5.6, 9.6, 11.2], glass_sidelights=[(20.1, 22.8)])
    # South corridor wall (ly = 8.65, lx = 5.40..25.40) separating Corridor from Core Switch Vault (double-wide security doors at x=9.5, 22.0)
    add_door_opening_x(struct, 5.40, 25.40, 8.65, 0.00, mat_wall="drywall_vault", door_w=1.35, doors=[9.5, 22.0])
    # East Lobby west wall (lx = 23.50, ly = 10.65..18.12) separating NOC from NE entry/stair zone
    add_door_opening_y(struct, 10.65, 18.12, 23.50, 0.00, doors=[14.2])
    # Vault east wall (lx = 25.40, ly = 0.48..8.65) separating Core Vault from SE Office & Lobby
    add_door_opening_y(struct, 0.48, 8.65, 25.40, 0.00, mat_wall="drywall_vault")
    # SE Suite north wall (ly = 4.95, lx = 25.40..32.90) with door into Lobby
    add_door_opening_x(struct, 25.40, 32.90, 4.95, 0.00, doors=[27.2])
    # Restroom divider walls (lx = 7.45 separating NW Restrooms from NOC; lx = 3.90 separating Men's & Women's)
    add_door_opening_y(struct, 10.65, 18.12, 7.45, 0.00)
    add_door_opening_y(struct, 10.65, 18.12, 3.90, 0.00)
    # West Service/UPS east wall (lx = 5.40, ly = 0.48..8.65) separating UPS/Receiving from Switch Vault
    add_door_opening_y(struct, 0.48, 8.65, 5.40, 0.00, door_w=1.20, doors=[6.4])
    # SW Stairwell enclosure walls: lx=1.72 separating from exterior alcove (with interior entry opening behind alcove door), lx=4.95 east, ly=4.55 north
    add_door_opening_y(struct, 0.40, 4.55, 1.72, 0.00, open_passages=[(1.00, 2.10, 2.25)])
    add_door_opening_y(struct, 0.40, 4.55, 4.95, 0.00)
    add_door_opening_x(struct, 1.72, 4.95, 4.55, 0.00, doors=[4.0])
    # West perimeter & South perimeter interior cove baseboards (offset inward 0.015m)
    struct.box(WALL_T, WALL_T + 0.016, 4.55, 18.10, 0.005, 0.11, "baseboard")
    struct.box(5.40, 25.40, 0.456, 0.472, 0.005, 0.11, "baseboard")
    struct.box(7.45, 22.32, 18.11, 18.125, 0.005, 0.11, "baseboard")

    # L1 Lighting & Diffusers (100% Native Emissive!)
    add_troffer_grid(struct, [25.2, 27.6, 29.6], [6.8, 9.6, 11.6], Z_L1_CEIL, diffusers=[(26.4, 8.2), (28.6, 10.6)]) # Lobby
    add_troffer_grid(struct, [27.4, 30.6], [1.6, 3.6], Z_L1_CEIL, diffusers=[(29.0, 2.6)]) # SE Suite
    add_troffer_grid(struct, [9.2, 12.2, 15.2, 18.2, 21.2], [12.4, 15.0, 16.9], Z_L1_CEIL, diffusers=[(10.7, 13.7), (16.7, 13.7), (20.0, 16.0)]) # NOC
    add_troffer_grid(struct, [6.5, 10.5, 14.5, 18.5, 22.2], [9.65], Z_L1_CEIL, diffusers=[(12.5, 9.65), (20.4, 9.65)]) # Corridor
    add_troffer_grid(struct, [2.1, 5.6], [12.8, 15.8], Z_L1_CEIL, diffusers=[(2.1, 14.3), (5.6, 14.3)]) # Restrooms
    add_troffer_grid(struct, [2.8], [6.4, 8.8], Z_L1_CEIL) # West receiving/UPS
    # Illuminated red EXIT signs over main lobby entry & corridor ends
    for ex, ey in [(29.8, 10.1), (23.3, 9.65), (5.5, 9.65)]:
        furn.box(ex - 0.03, ex + 0.03, ey - 0.22, ey + 0.22, 2.62, 2.82, "rack_black")
        furn.box(ex - 0.038, ex + 0.038, ey - 0.18, ey + 0.18, 2.65, 2.79, "exit_sign")

    # --- L1 HERO ROOM 1: EAST MAIN LOBBY & RECEPTION ---
    # Reception / Security Desk (lx=25.8..27.4, ly=8.4..10.8)
    furn.box(25.80, 26.55, 8.40, 10.80, 0.012, 0.96, "wood_oak")
    furn.box(26.55, 26.95, 8.40, 10.80, 0.012, 1.08, "wood_walnut")
    furn.box(26.45, 27.05, 8.35, 10.85, 1.08, 1.13, "counter_stone") # transaction counter
    furn.box(25.80, 26.55, 8.40, 10.80, 0.72, 0.76, "wood_oak")
    add_swivel_chair(furn, 25.35, 9.60, 0.012, facing="E")
    # Dual monitors on reception desk
    for my in (9.25, 9.95):
        furn.box(26.35, 26.42, my - 0.22, my + 0.22, 0.84, 1.12, "rack_black")
        furn.box(26.33, 26.35, my - 0.20, my + 0.20, 0.86, 1.10, "noc_screen_2")
    # Lobby Waiting Lounge along curved East wall (lx=29.2..31.5, ly=5.6..8.2)
    furn.box(28.9, 31.4, 5.5, 8.2, 0.012, 0.022, "carpet_noc") # area rug
    for cy_ch in (6.15, 7.55):
        # Modern leather club armchair
        furn.box(30.45, 31.15, cy_ch - 0.42, cy_ch + 0.42, 0.12, 0.44, "leather_lounge")
        furn.box(30.98, 31.18, cy_ch - 0.42, cy_ch + 0.42, 0.44, 0.84, "leather_lounge")
        furn.box(30.45, 31.15, cy_ch - 0.44, cy_ch - 0.34, 0.44, 0.64, "leather_lounge")
        furn.box(30.45, 31.15, cy_ch + 0.34, cy_ch + 0.44, 0.44, 0.64, "leather_lounge")
        for lx_l in (30.50, 31.10):
            for ly_l in (cy_ch - 0.38, cy_ch + 0.38):
                furn.box(lx_l - 0.02, lx_l + 0.02, ly_l - 0.02, ly_l + 0.02, 0.022, 0.12, "stainless")
    # Coffee table
    furn.box(29.35, 30.15, 6.25, 7.45, 0.40, 0.45, "wood_walnut")
    for lx_l in (29.42, 30.08):
        for ly_l in (6.32, 7.38):
            furn.box(lx_l - 0.025, lx_l + 0.025, ly_l - 0.025, ly_l + 0.025, 0.022, 0.40, "stainless")
    # Wall-mounted Purdue IT Lobby Directory & Campus Network Status Screen on West Lobby Wall (lx=25.48)
    furn.box(25.48, 25.54, 5.80, 7.70, 1.25, 2.35, "rack_black")
    furn.box(25.54, 25.56, 5.86, 7.64, 1.31, 2.29, "noc_screen_1")

    # --- L1 HERO ROOM 2: NORTH RIBBON-WINDOW NETWORK OPERATIONS CENTER (NOC) ---
    # 6-Screen Glowing Network Monitoring Video Wall mounted cleanly on south NOC wall (ly = 10.74, lx = 12.2..19.4)
    telecom.box(12.10, 19.50, 10.73, 10.80, 1.15, 2.78, "rack_black") # video wall backing frame
    scr_mats = ["noc_screen_1", "noc_screen_2", "noc_screen_3", "noc_screen_1", "noc_screen_3", "noc_screen_2"]
    for row in range(2):
        for col in range(3):
            sx0 = 12.25 + col * 2.40
            sz0 = 1.24 + row * 0.76
            telecom.box(sx0, sx0 + 2.26, 10.80, 10.84, sz0, sz0 + 0.68, "rack_black")
            telecom.box(sx0 + 0.04, sx0 + 2.22, 10.84, 10.855, sz0 + 0.04, sz0 + 0.64, scr_mats[row*3 + col])
    # 2 Rows x 4 Operator Consoles facing SOUTH toward the Video Wall (aligned beneath North ribbon glazing!)
    for r_idx, ry in enumerate([13.20, 15.80]):
        for c_idx, rx in enumerate([9.6, 12.8, 16.0, 19.2]):
            add_workstation_desk(telecom, rx, ry, 0.012, w=2.20, d=0.88, facing="S", dual_mon=True, screen_mat=scr_mats[(r_idx*4+c_idx)%6], mat_top="wood_oak")
            add_swivel_chair(telecom, rx, ry + 0.72, 0.012, facing="S")
    # NOC East wall reference bookshelf & incident status whiteboard
    add_bookcase(telecom, 22.95, 23.38, 15.40, 17.60, 0.012, facing="W")
    telecom.box(23.38, 23.42, 11.40, 13.40, 1.05, 2.20, "bronze_frame")
    telecom.box(23.36, 23.38, 11.44, 13.36, 1.09, 2.16, "whiteboard")

    # --- L1 HERO ROOM 3: CORE CAMPUS TELECOM SWITCH & SERVER VAULT (BDF / DATA CENTER) ---
    # 3 Rows x 6 = 18 Populated 42U Racks in hot-aisle / cold-aisle arrangement (lx=7.2..22.8, ly=1.8..7.4)
    row_ys = [2.40, 4.70, 7.00]
    row_facings = ["N", "S", "N"]
    rack_xs = [8.2, 10.0, 11.8, 14.8, 16.6, 18.4]
    for r_i, (ry, rfac) in enumerate(zip(row_ys, row_facings)):
        for c_i, rx in enumerate(rack_xs):
            add_server_rack_42u(telecom, rx, ry, 0.012, facing=rfac, seed=r_i*7 + c_i)
        # Continuous Overhead Yellow Fiber-Optic Cable Tray suspended cleanly on threaded rods from Z_L2_SLAB_BOT (3.97)!
        z_tray = 2.68
        telecom.box(7.6, 19.2, ry - 0.22, ry + 0.22, z_tray, z_tray + 0.04, "cable_yellow")
        telecom.box(7.6, 19.2, ry - 0.22, ry - 0.18, z_tray + 0.04, z_tray + 0.14, "cable_yellow")
        telecom.box(7.6, 19.2, ry + 0.18, ry + 0.22, z_tray + 0.04, z_tray + 0.14, "cable_yellow")
        # Blue & yellow fiber trunk bundles resting inside tray
        telecom.box(7.7, 19.1, ry - 0.10, ry - 0.02, z_tray + 0.04, z_tray + 0.10, "cable_blue")
        telecom.box(7.7, 19.1, ry + 0.02, ry + 0.10, z_tray + 0.04, z_tray + 0.10, "cable_yellow")
        # Threaded suspension rods anchored solidly into Z_L2_SLAB_BOT (3.97)!
        for rod_x in [8.0, 11.5, 15.0, 18.8]:
            for rod_y in (ry - 0.20, ry + 0.20):
                telecom.cylinder(rod_x, rod_y, z_tray + 0.14, Z_L2_SLAB_BOT, 0.012, "galv_steel", 8)
    # Cross-connecting overhead fiber spine tray along X=13.3
    telecom.box(13.05, 13.55, 2.20, 7.20, 2.86, 2.94, "cable_yellow")
    # 3 CRAC (Computer Room Air Conditioning) Perimeter Units along South expansion wall (ly=0.52..1.35)
    for crac_x in [9.5, 15.0, 20.5]:
        telecom.box(crac_x - 1.10, crac_x + 1.10, 0.52, 1.38, 0.012, 2.25, "crac_white")
        telecom.box(crac_x - 0.90, crac_x + 0.90, 1.38, 1.40, 1.50, 2.08, "rtu_louver")
        telecom.box(crac_x - 0.25, crac_x + 0.25, 1.38, 1.405, 1.10, 1.34, "noc_screen_3")
    # Red Clean-Agent Fire Suppression Cylinders & Diagnostic Crash Cart at East Vault Aisle (lx=21.5..24.4)
    for fc_y in [1.4, 2.0, 2.6]:
        telecom.cylinder(24.65, fc_y, 0.014, 1.65, 0.18, "fire_red", 14)
        telecom.cylinder(24.65, fc_y, 1.65, 1.82, 0.06, "stainless", 10)
    # Rolling diagnostic crash-cart terminal in Vault foreground aisle
    telecom.box(20.80, 21.55, 5.45, 6.10, 0.88, 0.92, "stainless")
    telecom.box(20.80, 21.55, 5.45, 6.10, 0.16, 0.20, "stainless")
    for cx_c in (20.85, 21.50):
        for cy_c in (5.50, 6.05):
            telecom.cylinder(cx_c, cy_c, 0.014, 0.16, 0.04, "rack_black", 8)
            telecom.box(cx_c - 0.02, cx_c + 0.02, cy_c - 0.02, cy_c + 0.02, 0.20, 0.88, "stainless")
    telecom.box(20.92, 21.42, 5.55, 5.95, 0.92, 0.95, "rack_black") # laptop base
    telecom.box(20.92, 21.42, 5.55, 5.59, 0.95, 1.26, "rack_black") # laptop lid
    telecom.box(20.95, 21.39, 5.59, 5.60, 0.98, 1.23, "noc_screen_1")
    # Vault Overhead Linear Industrial LED High-Bay Strips anchored by rods to Z_L2_SLAB_BOT (3.97)
    for ay in [3.55, 5.85]:
        for ax in [8.8, 13.3, 17.8, 22.2]:
            telecom.box(ax - 1.25, ax + 1.25, ay - 0.10, ay + 0.10, 3.22, 3.28, "white_sign")
            telecom.box(ax - 1.20, ax + 1.20, ay - 0.07, ay + 0.07, 3.20, 3.22, "led_linear")
            for rx_r in (ax - 1.0, ax + 1.0):
                telecom.cylinder(rx_r, ay, 3.28, Z_L2_SLAB_BOT, 0.010, "galv_steel", 6)

    # --- L1 SE PROJECT & FIBER ROUTING SUITE (aligns with SE L1 2x2 Window!) ---
    furn.box(27.80, 30.80, 1.40, 2.75, 0.72, 0.77, "wood_walnut") # conference table
    for lx_t in (28.2, 30.4):
        furn.box(lx_t - 0.08, lx_t + 0.08, 1.65, 2.50, 0.012, 0.72, "rack_black")
    for cx_c in (28.5, 30.1):
        add_swivel_chair(furn, cx_c, 0.92, 0.012, facing="N")
        add_swivel_chair(furn, cx_c, 3.22, 0.012, facing="S")
    furn.box(25.50, 25.54, 1.10, 3.60, 1.05, 2.25, "bronze_frame")
    furn.box(25.54, 25.56, 1.14, 3.56, 1.09, 2.21, "whiteboard")
    add_bookcase(furn, 25.50, 25.92, 3.80, 4.82, 0.012, facing="E")

    # --- L1 NW ADA RESTROOMS (Men's lx=0.40..3.83, Women's lx=3.97..7.38) ---
    for r_x0, r_x1 in [(0.42, 3.82), (3.98, 7.36)]:
        # Ceramic wainscot wall cladding (offset 0.012m from drywall to prevent Z-fight)
        struct.box(r_x0 + 0.02, r_x1 - 0.02, 18.08, 18.10, 0.012, 1.60, "ceramic_wall")
        # Stone vanity counter + 2 recessed white porcelain sinks + backlit mirror
        furn.box(r_x0 + 0.15, r_x1 - 0.15, 17.42, 18.06, 0.80, 0.86, "counter_stone")
        furn.box(r_x0 + 0.20, r_x1 - 0.20, 17.50, 18.06, 0.66, 0.80, "wood_oak")
        for sx in (r_x0 + 0.95, r_x1 - 0.95):
            furn.cylinder(sx, 17.74, 0.84, 0.87, 0.22, "porcelain", 14)
            furn.box(sx - 0.02, sx + 0.02, 17.92, 18.00, 0.86, 0.98, "stainless")
        furn.box(r_x0 + 0.30, r_x1 - 0.30, 18.04, 18.07, 1.06, 2.08, "stainless")
        furn.box(r_x0 + 0.34, r_x1 - 0.34, 18.02, 18.04, 1.10, 2.04, "mirror")
        # 2 Toilet Stalls along west/east side with slate partitions & porcelain toilets
        for st_y in [13.0, 14.8]:
            furn.box(r_x0 + 0.04, r_x0 + 1.55, st_y - 0.02, st_y + 0.02, 0.25, 2.05, "partition_slate")
            furn.box(r_x0 + 1.53, r_x0 + 1.57, st_y - 0.85, st_y - 0.04, 0.25, 2.05, "partition_slate")
            # Porcelain toilet & tank
            furn.box(r_x0 + 0.08, r_x0 + 0.30, st_y - 0.65, st_y - 0.25, 0.42, 0.84, "porcelain")
            furn.cylinder(r_x0 + 0.46, st_y - 0.45, 0.012, 0.42, 0.19, "porcelain", 12)

    # --- L1 WEST RECEIVING / UPS BATTERY BAY ---
    for ux in [4.55]:
        for uy in [5.4, 7.2, 9.0]:
            telecom.box(ux - 0.45, ux + 0.45, uy - 0.55, uy + 0.55, 0.012, 2.05, "rack_face")
            telecom.box(ux - 0.47, ux - 0.45, uy - 0.25, uy + 0.25, 1.35, 1.65, "noc_screen_3")
    # Heavy steel storage shelving & rolling telecom cable spool cart
    furn.box(1.10, 2.40, 8.60, 9.45, 0.012, 0.90, "galv_steel")
    furn.box(1.10, 2.40, 8.60, 9.45, 0.90, 0.94, "wood_oak")

    # =========================================================================
    # LEVEL 2 INTERIOR ROOMS (Z = 4.27..7.45)
    # =========================================================================
    z2 = Z_L2
    # L2 Finished Floors (100% strictly non-overlapping, ZERO Z-fighting across all rooms!)
    struct.box(25.42, 27.60, 4.97, 12.58, z2 + 0.004, z2 + 0.010, "terrazzo", face_mats={"bottom": None})
    struct.box(23.52, 25.42, 8.82, 12.58, z2 + 0.004, z2 + 0.010, "terrazzo", face_mats={"bottom": None})
    # Curved East Gallery terrazzo strictly NORTH of SE Director's Office wall (ly >= 4.97 -> ZERO overlap with SE carpet!)
    east_l2_terrazzo_poly = [
        (27.60, 4.97),
        (arc_x_at_y(4.97, -WALL_T - 0.03), 4.97),
    ]
    for k in range(1, 10):
        ang = 4.04 + (23.5 - 4.04) * k / 10.0
        east_l2_terrazzo_poly.append(arc_pt(ang, -WALL_T - 0.03))
    east_l2_terrazzo_poly.append((27.60, 12.58))
    struct.prism_poly(east_l2_terrazzo_poly, z2 + 0.004, z2 + 0.010, "terrazzo", mat_top="terrazzo", mat_bot=None)
    struct.box(5.42, 23.48, 8.82, 10.88, z2 + 0.004, z2 + 0.010, "carpet_noc", face_mats={"bottom": None})
    struct.box(7.47, 23.48, 10.92, 18.08, z2 + 0.004, z2 + 0.010, "carpet_office", face_mats={"bottom": None})
    struct.box(0.40, 7.43, 10.92, 18.08, z2 + 0.004, z2 + 0.010, "carpet_office", face_mats={"bottom": None})
    struct.box(0.40, 4.88, 4.62, 10.88, z2 + 0.004, z2 + 0.010, "carpet_office", face_mats={"bottom": None})
    struct.box(4.88, 5.42, 8.82, 10.88, z2 + 0.004, z2 + 0.010, "carpet_office", face_mats={"bottom": None})
    struct.box(5.02, 15.18, 0.48, 8.78, z2 + 0.004, z2 + 0.010, "raised_floor", face_mats={"bottom": None})
    struct.box(15.22, 25.38, 0.48, 8.78, z2 + 0.004, z2 + 0.010, "carpet_noc", face_mats={"bottom": None})
    struct.box(25.42, 29.66, 0.48, 4.93, z2 + 0.004, z2 + 0.010, "carpet_office", face_mats={"bottom": None})
    struct.box(29.66, 33.00, -0.55, 4.93, z2 + 0.004, z2 + 0.010, "carpet_office", face_mats={"bottom": None})

    # L2 ACT Ceiling across entire Level 2 (curved polygon on East lobe so ZERO ledges poke out!)
    struct.box(0.40, 27.58, 0.48, 18.10, Z_L2_CEIL, Z_L2_CEIL + 0.04, "act_ceil")
    struct.prism_poly(east_l2_poly, Z_L2_CEIL, Z_L2_CEIL + 0.04, "act_ceil", mat_top="act_ceil", mat_bot="act_ceil")

    # L2 Interior Partition Walls (100% aligned with ALL 3 North, 3 West, and 1 SE Level 2 windows!)
    add_door_opening_x(struct, 0.40, 23.50, 10.90, z2, doors=[4.2, 9.2, 14.2, 19.2])
    for ox_div in [7.45, 12.60, 17.50, 23.50]:
        add_door_opening_y(struct, 10.90, 18.12, ox_div, z2)
    add_door_opening_x(struct, 4.95, 25.40, 8.80, z2, doors=[9.2, 18.5, 22.8], glass_sidelights=[(19.6, 21.8)])
    add_door_opening_y(struct, 0.48, 8.80, 15.20, z2)
    # Continuous fire-rated SW Stairwell East wall all the way up through L2 (lx=4.95, ly=0.40..8.80 -> seals L2 Fiber Lab cleanly!)
    add_door_opening_y(struct, 0.40, 8.80, 4.95, z2, doors=[6.8])
    add_door_opening_y(struct, 8.80, 10.90, 5.40, z2)
    add_door_opening_x(struct, 0.40, 4.95, 4.60, z2, doors=[2.5]) # door into SW Stairwell L2 landing!
    # SE Director's Office walls (lx = 25.40, ly = 0.48..8.80; ly = 4.95, lx = 25.40..32.90)
    add_door_opening_y(struct, 0.48, 8.80, 25.40, z2)
    add_door_opening_x(struct, 25.40, 32.90, 4.95, z2, doors=[27.2])
    # Perimeter cove baseboards on L2
    struct.box(WALL_T, WALL_T + 0.016, 4.60, 18.10, z2 + 0.008, z2 + 0.11, "baseboard")
    struct.box(5.40, 25.40, 0.456, 0.472, z2 + 0.008, z2 + 0.11, "baseboard")
    struct.box(7.45, 22.32, 18.11, 18.125, z2 + 0.008, z2 + 0.11, "baseboard")

    # L2 Lighting & HVAC Diffusers (100% Native Emissive 2x2 LED Troffers!)
    add_troffer_grid(struct, [25.6, 28.4, 30.8], [6.8, 9.8, 11.4], Z_L2_CEIL, diffusers=[(27.0, 8.3), (29.6, 10.6)]) # L2 Gallery
    add_troffer_grid(struct, [27.4, 30.6], [1.6, 3.6], Z_L2_CEIL, diffusers=[(29.0, 2.6)]) # SE Director's Office
    add_troffer_grid(struct, [17.4, 20.3, 23.2], [2.4, 5.0, 7.2], Z_L2_CEIL, diffusers=[(18.8, 3.7), (21.8, 6.1)]) # Executive Conference
    add_troffer_grid(struct, [7.6, 10.4, 13.2], [2.6, 6.2], Z_L2_CEIL, diffusers=[(9.0, 4.4), (11.8, 4.4)]) # L2 Fiber Lab
    add_troffer_grid(struct, [9.8, 15.0, 20.2], [13.2, 16.0], Z_L2_CEIL, diffusers=[(9.8, 14.6), (15.0, 14.6), (20.2, 14.6)]) # 3 N Offices
    add_troffer_grid(struct, [2.4, 5.2], [13.2, 16.0], Z_L2_CEIL, diffusers=[(3.8, 14.6)]) # NW Workroom
    add_troffer_grid(struct, [2.8], [6.6, 9.2], Z_L2_CEIL) # West Analyst Office
    add_troffer_grid(struct, [7.5, 11.5, 15.5, 19.5, 23.2], [9.85], Z_L2_CEIL, diffusers=[(13.5, 9.85)]) # L2 Corridor

    # --- L2 HERO ROOM 1: EXECUTIVE CONFERENCE & TRAINING ROOM (lx=15.2..25.4, ly=0.48..8.80) ---
    # Grand Walnut Conference Table (lx=17.4..23.2, ly=3.6..5.4) with tabletop power grommets & Polycom phone
    furn.box(17.40, 23.20, 3.65, 5.35, z2 + 0.72, z2 + 0.78, "wood_walnut")
    for px in (18.4, 20.3, 22.2):
        furn.box(px - 0.14, px + 0.14, 4.05, 4.95, z2 + 0.008, z2 + 0.72, "rack_black")
        # Flush recessed metal power/data grommet box (clean 3mm offset above tabletop)
        furn.box(px - 0.12, px + 0.12, 4.40, 4.60, z2 + 0.783, z2 + 0.798, "stainless")
    # Polycom conference speakerphone
    furn.cylinder(20.30, 4.50, z2 + 0.78, z2 + 0.84, 0.16, "rack_black", 6)
    # 10 Contoured 5-star Executive Swivel Chairs (4 north, 4 south, 1 east, 1 west)
    for cx_ch in [18.1, 19.55, 21.05, 22.5]:
        add_swivel_chair(furn, cx_ch, 3.12, z2 + 0.008, facing="N")
        add_swivel_chair(furn, cx_ch, 5.88, z2 + 0.008, facing="S")
    add_swivel_chair(furn, 16.85, 4.50, z2 + 0.008, facing="E")
    add_swivel_chair(furn, 23.75, 4.50, z2 + 0.008, facing="W")
    # 85-inch Glowing Presentation Display on West wall (lx=15.28) + Credenza below
    furn.box(15.28, 15.35, 3.20, 5.80, z2 + 1.12, z2 + 2.52, "rack_black")
    furn.box(15.35, 15.37, 1.35 + 1.92, 5.72, z2 + 1.18, z2 + 2.46, "noc_screen_1")
    furn.box(15.28, 15.82, 2.80, 6.20, z2 + 0.008, z2 + 0.78, "wood_walnut")
    furn.box(15.28, 15.84, 2.78, 6.22, z2 + 0.78, z2 + 0.82, "counter_stone")
    # Wide Glass-Marker Whiteboard on South Wall (ly=0.52)
    furn.box(17.2, 23.4, 0.50, 0.54, z2 + 1.00, z2 + 2.28, "bronze_frame")
    furn.box(17.25, 23.35, 0.54, 0.56, z2 + 1.04, z2 + 2.24, "whiteboard")
    # Acoustic wall panels on East wall (lx=25.28)
    for ay in [2.2, 4.5, 6.8]:
        furn.box(25.28, 25.33, ay - 0.75, ay + 0.75, z2 + 0.95, z2 + 2.35, "drywall_accent")

    # --- L2 HERO ROOM 2: EAST CURVED GALLERY & DETAILED STAFF KITCHENETTE BREAK LOUNGE ---
    # Base & upper cabinets with recessed-panel oak doors, dark toe-kick & stainless bar pulls!
    furn.box(25.48, 26.08, 5.30, 8.40, z2 + 0.010, z2 + 0.11, "baseboard")  # recessed toe-kick
    furn.box(25.48, 26.15, 5.30, 8.40, z2 + 0.11, z2 + 0.88, "wood_oak")    # lower cabinet carcass
    furn.box(25.48, 26.20, 5.28, 8.42, z2 + 0.88, z2 + 0.93, "counter_stone")
    furn.box(25.48, 25.52, 5.30, 8.40, z2 + 0.93, z2 + 1.52, "ceramic_wall") # tiled backsplash
    furn.box(25.48, 25.88, 5.30, 8.40, z2 + 1.52, z2 + 2.36, "wood_oak")     # upper cabinet carcass
    # 5 Detailed cabinet door fronts + stainless bar pulls on BOTH lower and upper cabinets
    for c_i in range(5):
        ya = 5.34 + c_i * 0.61
        yb = ya + 0.56
        # Lower door front + pull
        furn.box(26.15, 26.175, ya, yb, z2 + 0.14, z2 + 0.85, "wood_walnut")
        furn.box(26.175, 26.20, ya + 0.06, ya + 0.09, z2 + 0.68, z2 + 0.80, "stainless")
        # Upper door front + pull
        furn.box(25.88, 25.905, ya, yb, z2 + 1.55, z2 + 2.33, "wood_walnut")
        furn.box(25.905, 25.93, ya + 0.06, ya + 0.09, z2 + 1.60, z2 + 1.72, "stainless")
    # Recessed stainless sink basin + arched gooseneck faucet + coffee brewer + detailed microwave
    furn.box(25.62, 26.08, 6.18, 6.84, z2 + 0.93, z2 + 0.945, "stainless")
    furn.box(25.67, 26.03, 6.23, 6.79, z2 + 0.945, z2 + 0.952, "rack_black") # dark recessed sink basin
    furn.cylinder(25.58, 6.51, z2 + 0.93, z2 + 1.24, 0.018, "stainless", 10)
    furn.box(25.58, 25.74, 6.495, 6.525, z2 + 1.22, z2 + 1.25, "stainless")
    # Coffee maker w/ glass carafe (ly=5.55..5.95)
    furn.box(25.58, 25.92, 5.56, 5.88, z2 + 0.93, z2 + 1.30, "rack_black")
    furn.cylinder(25.80, 5.72, z2 + 0.94, z2 + 1.14, 0.09, "glass_int", 12)
    # Microwave w/ dark glass window & stainless trim (ly=7.25..7.85)
    furn.box(25.58, 26.02, 7.25, 7.85, z2 + 0.93, z2 + 1.26, "stainless")
    furn.box(26.02, 26.035, 7.30, 7.68, z2 + 0.97, z2 + 1.22, "rack_black")
    furn.box(26.02, 26.035, 7.72, 7.82, z2 + 1.00, z2 + 1.20, "noc_screen_3")
    # Detailed 2-Door Stainless Refrigerator w/ freezer split seam & vertical brushed-steel handles!
    furn.box(25.50, 26.22, 8.55, 9.35, z2 + 0.010, z2 + 1.98, "stainless")
    furn.box(26.22, 26.25, 8.56, 9.34, z2 + 0.06, z2 + 1.38, "stainless")   # lower fridge door
    furn.box(26.22, 26.25, 8.56, 9.34, z2 + 1.41, z2 + 1.96, "stainless")   # upper freezer door
    furn.box(26.22, 26.24, 8.56, 9.34, z2 + 1.38, z2 + 1.41, "rack_black")  # door reveal seam
    furn.box(26.25, 26.29, 8.62, 8.66, z2 + 0.85, z2 + 1.32, "rack_face")   # fridge handle
    furn.box(26.25, 26.29, 8.62, 8.66, z2 + 1.46, z2 + 1.88, "rack_face")   # freezer handle
    # 2 Round Bistro Tables + chairs in L2 East Gallery
    for by_t in [6.8, 9.6]:
        furn.cylinder(29.8, by_t, z2 + 0.72, z2 + 0.76, 0.52, "wood_oak", 16)
        furn.cylinder(29.8, by_t, z2 + 0.008, z2 + 0.72, 0.04, "rack_black", 10)
        furn.cylinder(29.8, by_t, z2 + 0.008, z2 + 0.03, 0.30, "rack_black", 12)
        add_swivel_chair(furn, 28.95, by_t, z2 + 0.008, facing="E")
        add_swivel_chair(furn, 30.65, by_t, z2 + 0.008, facing="W")

    # --- L2 HERO ROOM 3: 3 DIFFERENTIATED NORTH ENGINEERING OFFICES (Aligned 1:1 with 3 North L2 Windows!) ---
    # Office 203 (West: lx=7.45..12.60, window x=9.35..11.00) - Cybersecurity & Operations Manager
    add_workstation_desk(furn, 10.20, 15.80, z2 + 0.008, w=1.80, d=0.82, facing="S", dual_mon=True, screen_mat="noc_screen_2", mat_top="wood_walnut")
    add_swivel_chair(furn, 10.20, 16.55, z2 + 0.008, facing="S")
    furn.cylinder(9.60, 12.80, z2 + 0.72, z2 + 0.76, 0.55, "wood_walnut", 16) # small meeting table
    furn.cylinder(9.60, 12.80, z2 + 0.008, z2 + 0.72, 0.04, "rack_black", 10)
    add_swivel_chair(furn, 8.75, 12.80, z2 + 0.008, facing="E")
    add_swivel_chair(furn, 10.45, 12.80, z2 + 0.008, facing="W")
    add_bookcase(furn, 12.12, 12.50, 12.20, 14.40, z2 + 0.008, facing="W")

    # Office 202 (Center: lx=12.60..17.50, window x=14.05..15.70) - Campus Voice & Wireless RF Lab Office
    add_workstation_desk(furn, 14.85, 15.90, z2 + 0.008, w=2.10, d=0.85, facing="S", dual_mon=True, screen_mat="noc_screen_3", mat_top="wood_oak")
    add_swivel_chair(furn, 14.85, 16.65, z2 + 0.008, facing="S")
    # Secondary RF engineering test bench along West wall of Office 202
    furn.box(12.74, 13.54, 12.20, 15.00, z2 + 0.74, z2 + 0.79, "counter_stone")
    furn.box(12.78, 13.50, 12.26, 12.34, z2 + 0.008, z2 + 0.74, "rack_black")
    furn.box(12.78, 13.50, 14.86, 14.94, z2 + 0.008, z2 + 0.74, "rack_black")
    furn.box(12.84, 13.34, 13.10, 13.85, z2 + 0.79, z2 + 1.12, "rack_face") # spectrum analyzer
    furn.box(13.34, 13.36, 13.20, 13.75, z2 + 0.85, z2 + 1.06, "noc_screen_1")
    add_swivel_chair(furn, 14.05, 13.50, z2 + 0.008, facing="W")
    # Wall whiteboard & tall reference bookcase on East wall of Office 202 (lx=17.40)
    furn.box(17.38, 17.41, 13.80, 16.00, z2 + 1.08, z2 + 2.22, "bronze_frame")
    furn.box(17.36, 17.38, 13.84, 15.96, z2 + 1.12, z2 + 2.18, "whiteboard")
    add_bookcase(furn, 16.98, 17.38, 11.40, 13.30, z2 + 0.008, facing="W")

    # Office 201 (East: lx=17.50..23.50, window x=18.75..20.40) - Network Architecture Suite
    add_workstation_desk(furn, 19.65, 15.80, z2 + 0.008, w=1.95, d=0.84, facing="S", dual_mon=True, screen_mat="noc_screen_1", mat_top="wood_oak")
    add_swivel_chair(furn, 19.65, 16.55, z2 + 0.008, facing="S")
    add_bookcase(furn, 17.60, 17.98, 12.50, 14.90, z2 + 0.008, facing="E")
    furn.box(23.36, 23.40, 13.0, 16.0, z2 + 1.05, z2 + 2.22, "bronze_frame")
    furn.box(23.34, 23.36, 13.05, 15.95, z2 + 1.09, z2 + 2.18, "whiteboard")

    # --- L2 SE DIRECTOR'S OFFICE (Aligns with SE L2 2x2 Window!) ---
    add_workstation_desk(furn, 29.80, 2.30, z2 + 0.008, w=1.95, d=0.90, facing="N", dual_mon=True, screen_mat="noc_screen_2", mat_top="wood_walnut")
    add_swivel_chair(furn, 29.80, 1.48, z2 + 0.008, facing="N")
    add_swivel_chair(furn, 29.10, 3.35, z2 + 0.008, facing="S")
    add_swivel_chair(furn, 30.50, 3.35, z2 + 0.008, facing="S")
    add_bookcase(furn, 25.50, 25.92, 1.20, 3.80, z2 + 0.008, facing="E")

    # --- L2 FIBER TEST & DISTRIBUTION LAB (lx=5.40..15.20, ly=0.48..8.80) ---
    for rx_l in [7.2, 9.0, 10.8, 12.6]:
        add_server_rack_42u(telecom, rx_l, 2.40, z2 + 0.008, facing="N", seed=int(rx_l))
    telecom.box(6.6, 13.2, 2.20, 2.60, z2 + 2.62, z2 + 2.74, "cable_yellow")
    # ESD Fiber Splicing Workbenches
    for bx in [8.2, 11.8]:
        add_workstation_desk(telecom, bx, 6.20, z2 + 0.008, w=2.20, d=0.90, facing="S", dual_mon=True, screen_mat="noc_screen_3", mat_top="counter_stone")
        add_swivel_chair(telecom, bx, 6.95, z2 + 0.008, facing="S")

    # --- L2 WEST ENGINEERING SUITES (Aligned with West L2 Windows #1 and #2!) ---
    # NW Open Systems Engineering Workroom (lx=0.40..7.45, ly=10.90..18.10; West Window #1 at y=13.10..14.75)
    for dx_w in [2.3, 5.2]:
        for dy_w in [13.4, 16.0]:
            add_workstation_desk(furn, dx_w, dy_w, z2 + 0.008, w=1.65, d=0.76, facing="N", dual_mon=True, screen_mat="noc_screen_1")
            add_swivel_chair(furn, dx_w, dy_w - 0.65, z2 + 0.008, facing="N")
    # West-Center Analyst Office (lx=0.40..5.40, ly=4.60..10.90; West Window #2 at y=6.50..8.15)
    add_workstation_desk(furn, 2.40, 7.35, z2 + 0.008, w=1.75, d=0.80, facing="E", dual_mon=True, screen_mat="noc_screen_2")
    add_swivel_chair(furn, 1.55, 7.35, z2 + 0.008, facing="E")
    add_bookcase(furn, 2.20, 4.40, 4.70, 5.10, z2 + 0.008, facing="N")

    for b in (struct, stairs, furn, telecom):
        b.finalize(coll)

# ---------------------------------------------------------------------------
# 8. Main Build, Metadata & Portable Asset Save
# ---------------------------------------------------------------------------
def main():
    scene, coll = reset_scene()
    M = build_materials()
    build_exterior(M, coll)
    build_interior(M, coll)

    # Stamp authoritative identity metadata on all collection objects
    for obj in coll.objects:
        obj["building_id"] = BID
        obj["purdue_gis_fid"] = 199
        obj["purdue_code"] = "TEL"
        obj["purdue_address"] = "191 N University Street"

    # Guarantee 0 LIGHT, 0 CAMERA, 0 stray objects outside Asset collection
    for ob in list(bpy.data.objects):
        if ob.name not in coll.objects:
            bpy.data.objects.remove(ob, do_unlink=True)
    for c in list(bpy.data.collections):
        if c.name not in ("Collection", COLL_NAME) and len(c.objects) == 0:
            bpy.data.collections.remove(c)
    scene.camera = None

    # Ensure portable save with zero external files
    bpy.ops.wm.save_as_mainfile(filepath=str(ASSET_PATH))

    # Print quick build stats
    total_v = sum(len(o.data.vertices) for o in coll.objects if o.type == "MESH")
    total_f = sum(len(o.data.polygons) for o in coll.objects if o.type == "MESH")
    print(json.dumps({
        "saved_asset": str(ASSET_PATH),
        "scene": scene.name,
        "collection": coll.name,
        "objects": [o.name for o in coll.objects],
        "object_count": len(coll.objects),
        "total_verts": total_v,
        "total_faces": total_f,
        "materials_count": len(bpy.data.materials),
        "images_count": len(bpy.data.images),
        "lights_count": sum(1 for o in bpy.data.objects if o.type == "LIGHT"),
    }, indent=2))

if __name__ == "__main__":
    main()
