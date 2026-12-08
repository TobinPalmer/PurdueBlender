#!/usr/bin/env python3
"""
Build modular/site/libraries/campus_materials_library.blend (Wave 0: lib_materials).

Creates 37 photorealistic, packed, meter-scaled PBR campus materials using consistent
campus Object-space coordinates (1 Blender unit = 1.0 m) so adjacent precincts and
corridors stitch with zero seam mismatch. Marks every material as a Blender 5.3
Asset Browser asset with rich tags, descriptions, meter-scale metadata, and provenance.

Usage (from project root via WSL):
  "/mnt/c/Program Files/Blender Foundation/Blender 5.3/blender.exe" \
      --background --factory-startup \
      --python modular/site/libraries/build_campus_materials_library.py < /dev/null
"""

import json
import math
import os
import sys
from pathlib import Path

import bpy
import bmesh
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[3]
OUT_BLEND = ROOT / "modular" / "site" / "libraries" / "campus_materials_library.blend"
TEX_DIR = ROOT / "audit" / "site" / "lib_materials" / "source_textures"

AUTHOR = "PurdueMap Site Realism Swarm (lib-materials)"


# ---------------------------------------------------------------------------
# Color & node helpers (Blender 5.3 native, zero deprecated MixRGB/use_nodes)
# ---------------------------------------------------------------------------

def srgb_to_linear_ch(c: float) -> float:
    c = max(0.0, min(1.0, float(c)))
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def srgb(r: float, g: float, b: float, a: float = 1.0):
    return (srgb_to_linear_ch(r), srgb_to_linear_ch(g), srgb_to_linear_ch(b), a)


def hex_col(h: str, a: float = 1.0):
    h = h.lstrip("#")
    return srgb(int(h[0:2], 16) / 255.0, int(h[2:4], 16) / 255.0, int(h[4:6], 16) / 255.0, a)


def new_mat(
    name: str,
    category: str,
    description: str,
    meter_scale: float,
    provenance: str,
    roughness_range: str,
    coord_space: str = "Object (campus meters, 1 BU = 1.0 m)",
    tags=(),
):
    m = bpy.data.materials.new(name=name)
    # Blender 5.3 enables node trees by default; guard for safety
    if m.node_tree is None:
        m.use_nodes = True
    nt = m.node_tree
    ns = nt.nodes
    lk = nt.links
    ns.clear()

    out = ns.new("ShaderNodeOutputMaterial")
    out.location = (800, 0)
    bs = ns.new("ShaderNodeBsdfPrincipled")
    bs.location = (460, 0)
    lk.new(bs.outputs["BSDF"], out.inputs["Surface"])

    # Custom metadata properties required by Wave 0 spec & verify_site_module.py
    m["coordinate_space"] = coord_space
    m["coordinate_units"] = "Object-space campus meters"
    m["meter_scale"] = float(meter_scale)
    m["category"] = category
    m["provenance"] = provenance
    m["license"] = "CC0"
    m["roughness_range"] = roughness_range
    m["pbr_version"] = "1.0"

    # Asset Browser marking & metadata
    m.use_fake_user = True
    m.asset_mark()
    if m.asset_data is not None:
        m.asset_data.description = description
        m.asset_data.author = AUTHOR
        m.asset_data.license = "CC0"
        base_tags = ["purdue", "campus_site", "meter_scaled", category.lower().replace(" & ", "_").replace(", ", "_").replace(" ", "_")]
        for t in list(base_tags) + list(tags):
            m.asset_data.tags.new(t)

    return m, ns, lk, bs


def mix_rgba(ns, lk, blend_type="MIX", factor=0.5, a_val=None, b_val=None, loc=(0, 0)):
    node = ns.new("ShaderNodeMix")
    node.data_type = "RGBA"
    node.blend_type = blend_type
    node.clamp_factor = True
    node.location = loc
    if isinstance(factor, (int, float)):
        node.inputs[0].default_value = float(factor)
    else:
        lk.new(factor, node.inputs[0])
    if a_val is not None:
        if isinstance(a_val, tuple):
            node.inputs[6].default_value = a_val
        else:
            lk.new(a_val, node.inputs[6])
    if b_val is not None:
        if isinstance(b_val, tuple):
            node.inputs[7].default_value = b_val
        else:
            lk.new(b_val, node.inputs[7])
    return node


def color_ramp(ns, lk, fac_out, stops, loc=(0, 0), interpolation="LINEAR"):
    cr = ns.new("ShaderNodeValToRGB")
    cr.location = loc
    cr.color_ramp.interpolation = interpolation
    elems = cr.color_ramp.elements
    while len(elems) > 2:
        elems.remove(elems[-1])
    elems[0].position = stops[0][0]
    elems[0].color = stops[0][1]
    elems[1].position = stops[-1][0]
    elems[1].color = stops[-1][1]
    for pos, col in stops[1:-1]:
        e = elems.new(pos)
        e.color = col
    lk.new(fac_out, cr.inputs["Fac"])
    return cr


def map_range(ns, lk, val_out, fmin, fmax, tmin, tmax, clamp=True, loc=(0, 0)):
    mr = ns.new("ShaderNodeMapRange")
    mr.clamp = clamp
    mr.location = loc
    mr.inputs["From Min"].default_value = fmin
    mr.inputs["From Max"].default_value = fmax
    mr.inputs["To Min"].default_value = tmin
    mr.inputs["To Max"].default_value = tmax
    lk.new(val_out, mr.inputs["Value"])
    return mr


def math_node(ns, lk, op, a, b=None, clamp=False, loc=(0, 0)):
    mn = ns.new("ShaderNodeMath")
    mn.operation = op
    mn.use_clamp = clamp
    mn.location = loc
    if isinstance(a, (int, float)):
        mn.inputs[0].default_value = float(a)
    else:
        lk.new(a, mn.inputs[0])
    if b is not None:
        if isinstance(b, (int, float)):
            mn.inputs[1].default_value = float(b)
        else:
            lk.new(b, mn.inputs[1])
    return mn


def noise_node(ns, lk, vec_out, scale, detail=4.0, roughness=0.65, distortion=0.0, loc=(0, 0)):
    n = ns.new("ShaderNodeTexNoise")
    n.location = loc
    n.inputs["Scale"].default_value = scale
    n.inputs["Detail"].default_value = detail
    n.inputs["Roughness"].default_value = roughness
    n.inputs["Distortion"].default_value = distortion
    lk.new(vec_out, n.inputs["Vector"])
    return n


def voronoi_node(ns, lk, vec_out, scale, feature="F1", randomness=1.0, loc=(0, 0)):
    v = ns.new("ShaderNodeTexVoronoi")
    v.feature = feature
    v.location = loc
    v.inputs["Scale"].default_value = scale
    v.inputs["Randomness"].default_value = randomness
    lk.new(vec_out, v.inputs["Vector"])
    return v


def bump_node(ns, lk, height_out, strength, distance, normal_in=None, loc=(220, -240)):
    b = ns.new("ShaderNodeBump")
    b.location = loc
    b.inputs["Strength"].default_value = strength
    b.inputs["Distance"].default_value = distance
    lk.new(height_out, b.inputs["Height"])
    if normal_in is not None:
        lk.new(normal_in, b.inputs["Normal"])
    return b


def load_packed_image(path: Path, colorspace: str = "sRGB", name_override: str = None):
    if not path.exists():
        raise FileNotFoundError(f"Expected generated texture missing: {path}")
    img = bpy.data.images.load(str(path), check_existing=False)
    if name_override:
        img.name = name_override
    img.colorspace_settings.name = colorspace
    img.pack()
    return img


def set_viewport_color(mat, rgba_linear):
    mat.diffuse_color = rgba_linear


# ---------------------------------------------------------------------------
# CATEGORY 1: ROADWAY & MARKINGS
# ---------------------------------------------------------------------------

def build_asphalt_road_fresh():
    m, ns, lk, bs = new_mat(
        "Mat_Asphalt_Road_Fresh",
        "Roadway & Markings",
        "Freshly paved dark charcoal arterial roadway asphalt with fine crushed stone aggregate and subtle roller-pass variation.",
        meter_scale=1.0,
        provenance="Procedural campus-meter PBR calibrated against West Lafayette arterial resurfacing references.",
        roughness_range="0.78-0.88",
        tags=("asphalt", "road", "fresh"),
    )
    tc = ns.new("ShaderNodeTexCoord"); tc.location = (-1000, 0)

    # Roller-pass macro variation + medium binder variation
    macro = noise_node(ns, lk, tc.outputs["Object"], scale=0.35, detail=3.0, roughness=0.58, loc=(-720, 260))
    agg_vor = voronoi_node(ns, lk, tc.outputs["Object"], scale=88.0, feature="F1", randomness=0.95, loc=(-720, 20))
    fine_grit = noise_node(ns, lk, tc.outputs["Object"], scale=190.0, detail=6.0, roughness=0.78, loc=(-720, -220))

    # Dark charcoal binder with crisp mineral aggregate flecks
    binder_cr = color_ramp(ns, lk, macro.outputs["Fac"], [
        (0.22, srgb(0.115, 0.118, 0.122)),
        (0.55, srgb(0.155, 0.158, 0.162)),
        (0.82, srgb(0.195, 0.198, 0.202)),
    ], loc=(-400, 260))

    # Tiny pale granite/limestone stone chips inside fresh asphalt
    chip_cr = color_ramp(ns, lk, agg_vor.outputs["Color"], [
        (0.0, srgb(0.09, 0.092, 0.096)),
        (0.68, srgb(0.17, 0.173, 0.178)),
        (0.90, srgb(0.32, 0.315, 0.305)),
    ], loc=(-400, 20))

    col_mix = mix_rgba(ns, lk, "MIX", factor=0.36, a_val=binder_cr.outputs["Color"], b_val=chip_cr.outputs["Color"], loc=(-80, 180))
    lk.new(col_mix.outputs[2], bs.inputs["Base Color"])

    # Roughness: 0.78-0.88 (matte bitumen + stone, zero wet-plastic gloss)
    r_mix = math_node(ns, lk, "MULTIPLY_ADD", macro.outputs["Fac"], 0.65, loc=(-400, -140))
    r_sum = math_node(ns, lk, "ADD", r_mix.outputs["Value"], math_node(ns, lk, "MULTIPLY", fine_grit.outputs["Fac"], 0.35, loc=(-520, -240)).outputs["Value"], loc=(-220, -160))
    r_map = map_range(ns, lk, r_sum.outputs["Value"], 0.2, 0.85, 0.78, 0.88, loc=(20, -160))
    lk.new(r_map.outputs["Result"], bs.inputs["Roughness"])
    bs.inputs["Specular IOR Level"].default_value = 0.34

    # Multi-scale stone aggregate bump
    h_comb = math_node(ns, lk, "ADD",
                       math_node(ns, lk, "MULTIPLY", agg_vor.outputs["Distance"], 0.55, loc=(-320, -340)).outputs["Value"],
                       math_node(ns, lk, "MULTIPLY", fine_grit.outputs["Fac"], 0.45, loc=(-320, -460)).outputs["Value"],
                       loc=(-100, -380))
    bp = bump_node(ns, lk, h_comb.outputs["Value"], strength=0.40, distance=0.0038, loc=(200, -300))
    lk.new(bp.outputs["Normal"], bs.inputs["Normal"])

    set_viewport_color(m, srgb(0.16, 0.16, 0.17))
    return m


def build_asphalt_road_weathered():
    m, ns, lk, bs = new_mat(
        "Mat_Asphalt_Road_Weathered",
        "Roadway & Markings",
        "Weathered West Lafayette roadway asphalt with oxidized stone aggregate, macro wheel-track wear, subtle tar-sealed cracks, and strong roughness breakup.",
        meter_scale=1.0,
        provenance="Procedural campus-meter PBR calibrated against West Lafayette arterial pavement wear references.",
        roughness_range="0.80-0.95 (0.48 in tar-sealed cracks)",
        tags=("asphalt", "road", "weathered", "cracks"),
    )
    tc = ns.new("ShaderNodeTexCoord"); tc.location = (-1250, 0)

    # Broad oxidation & traffic lane wear
    macro = noise_node(ns, lk, tc.outputs["Object"], scale=0.28, detail=4.0, roughness=0.65, loc=(-960, 320))
    wear_med = noise_node(ns, lk, tc.outputs["Object"], scale=1.4, detail=5.0, roughness=0.72, loc=(-960, 120))
    agg_vor = voronoi_node(ns, lk, tc.outputs["Object"], scale=78.0, feature="F1", randomness=0.95, loc=(-960, -100))
    fine_grit = noise_node(ns, lk, tc.outputs["Object"], scale=170.0, detail=7.0, roughness=0.80, loc=(-960, -320))

    # Tar-sealed hairline cracks: noise-distorted Voronoi edge distance
    crack_warp_n = noise_node(ns, lk, tc.outputs["Object"], scale=1.6, detail=5.0, roughness=0.7, loc=(-960, -560))
    crack_warp = mix_rgba(ns, lk, "MIX", factor=0.24, a_val=tc.outputs["Object"], b_val=crack_warp_n.outputs["Color"], loc=(-740, -540))
    crack_vor = voronoi_node(ns, lk, crack_warp.outputs[2], scale=0.42, feature="DISTANCE_TO_EDGE", randomness=0.92, loc=(-520, -540))
    # Subtle localized crack mask so cracks don't cover every square meter uniformly
    crack_region = noise_node(ns, lk, tc.outputs["Object"], scale=0.22, detail=2.0, roughness=0.5, loc=(-740, -740))
    crack_line = map_range(ns, lk, crack_vor.outputs["Distance"], 0.000, 0.0095, 1.0, 0.0, loc=(-300, -540))
    crack_gate = map_range(ns, lk, crack_region.outputs["Fac"], 0.48, 0.64, 0.0, 1.0, loc=(-300, -720))
    crack_mask = math_node(ns, lk, "MULTIPLY", crack_line.outputs["Result"], crack_gate.outputs["Result"], clamp=True, loc=(-80, -600))

    # Oxidized gray-charcoal weathered road color
    base_cr = color_ramp(ns, lk, macro.outputs["Fac"], [
        (0.20, srgb(0.22, 0.222, 0.224)),
        (0.55, srgb(0.295, 0.295, 0.292)),
        (0.85, srgb(0.37, 0.365, 0.355)),
    ], loc=(-620, 320))

    # Exposed weathered stone chips (light gray/buff specks)
    chip_cr = color_ramp(ns, lk, agg_vor.outputs["Color"], [
        (0.0, srgb(0.18, 0.182, 0.185)),
        (0.60, srgb(0.30, 0.298, 0.292)),
        (0.88, srgb(0.49, 0.48, 0.46)),
    ], loc=(-620, 60))

    asph_col = mix_rgba(ns, lk, "MIX", factor=0.42, a_val=base_cr.outputs["Color"], b_val=chip_cr.outputs["Color"], loc=(-320, 200))
    # Subtle dark wheel-track wear mottling
    wear_tint = map_range(ns, lk, wear_med.outputs["Fac"], 0.25, 0.78, 0.86, 1.10, loc=(-560, -140))
    asph_mod = mix_rgba(ns, lk, "MULTIPLY", factor=0.85, a_val=asph_col.outputs[2], b_val=wear_tint.outputs["Result"], loc=(-120, 200))

    # Blend dark rubberized tar crack sealant over cracks
    final_col = mix_rgba(ns, lk, "MIX", factor=crack_mask.outputs["Value"], a_val=asph_mod.outputs[2], b_val=srgb(0.085, 0.086, 0.088), loc=(140, 200))
    lk.new(final_col.outputs[2], bs.inputs["Base Color"])

    # Roughness breakup: 0.82-0.95 oxidized stone, dropping to ~0.48 on smooth tar crack sealant
    r_surf = map_range(ns, lk, wear_med.outputs["Fac"], 0.22, 0.80, 0.82, 0.95, loc=(-120, -140))
    r_crack = mix_rgba(ns, lk, "MIX", factor=crack_mask.outputs["Value"], a_val=r_surf.outputs["Result"], b_val=(0.48, 0.48, 0.48, 1.0), loc=(140, -140))
    lk.new(r_crack.outputs[2], bs.inputs["Roughness"])
    bs.inputs["Specular IOR Level"].default_value = 0.30

    # Stone bump + slightly proud/grooved tar crack seam
    h_stone = math_node(ns, lk, "ADD",
                        math_node(ns, lk, "MULTIPLY", agg_vor.outputs["Distance"], 0.60, loc=(-560, -340)).outputs["Value"],
                        math_node(ns, lk, "MULTIPLY", fine_grit.outputs["Fac"], 0.40, loc=(-560, -440)).outputs["Value"],
                        loc=(-340, -360))
    h_final = math_node(ns, lk, "SUBTRACT", h_stone.outputs["Value"], math_node(ns, lk, "MULTIPLY", crack_mask.outputs["Value"], 0.35, loc=(-60, -440)).outputs["Value"], loc=(80, -360))
    bp = bump_node(ns, lk, h_final.outputs["Value"], strength=0.48, distance=0.005, loc=(260, -320))
    lk.new(bp.outputs["Normal"], bs.inputs["Normal"])

    set_viewport_color(m, srgb(0.30, 0.30, 0.30))
    return m


def build_asphalt_cycletrack_smooth():
    m, ns, lk, bs = new_mat(
        "Mat_Asphalt_CycleTrack_Smooth",
        "Roadway & Markings",
        "Third Street Promenade smooth micro-surfaced slate-charcoal asphalt with matte-satin acrylic anti-slip sealcoat.",
        meter_scale=1.0,
        provenance="Procedural campus-meter PBR calibrated against Third Street Promenade cross-section audit (street_view_pavement_audit.md).",
        roughness_range="0.72-0.82",
        tags=("asphalt", "cycletrack", "third_street", "smooth"),
    )
    tc = ns.new("ShaderNodeTexCoord"); tc.location = (-960, 0)
    macro = noise_node(ns, lk, tc.outputs["Object"], scale=0.45, detail=3.0, roughness=0.55, loc=(-680, 220))
    fine = noise_node(ns, lk, tc.outputs["Object"], scale=145.0, detail=6.0, roughness=0.75, loc=(-680, -60))

    cr = color_ramp(ns, lk, macro.outputs["Fac"], [
        (0.20, srgb(0.175, 0.180, 0.190)),
        (0.55, srgb(0.215, 0.220, 0.230)),
        (0.85, srgb(0.255, 0.260, 0.268)),
    ], loc=(-360, 220))
    grit_tint = map_range(ns, lk, fine.outputs["Fac"], 0.25, 0.78, 0.90, 1.08, loc=(-360, -20))
    col = mix_rgba(ns, lk, "MULTIPLY", factor=0.75, a_val=cr.outputs["Color"], b_val=grit_tint.outputs["Result"], loc=(-40, 160))
    lk.new(col.outputs[2], bs.inputs["Base Color"])

    r_map = map_range(ns, lk, macro.outputs["Fac"], 0.2, 0.8, 0.72, 0.82, loc=(0, -120))
    lk.new(r_map.outputs["Result"], bs.inputs["Roughness"])
    bs.inputs["Specular IOR Level"].default_value = 0.36

    bp = bump_node(ns, lk, fine.outputs["Fac"], strength=0.25, distance=0.0020, loc=(220, -240))
    lk.new(bp.outputs["Normal"], bs.inputs["Normal"])

    set_viewport_color(m, srgb(0.21, 0.22, 0.23))
    return m


def build_thermoplastic_paint(name, description, col_lo, col_mid, col_hi, r_lo, r_hi, bump_str, bump_dist, tags=()):
    m, ns, lk, bs = new_mat(
        name,
        "Roadway & Markings",
        description,
        meter_scale=1.0,
        provenance="Procedural campus-meter MUTCD/FHWA roadway marking PBR calibrated for West Lafayette / Purdue corridors.",
        roughness_range=f"{r_lo:.2f}-{r_hi:.2f}",
        tags=("paint", "marking") + tuple(tags),
    )
    tc = ns.new("ShaderNodeTexCoord"); tc.location = (-980, 0)
    wear = noise_node(ns, lk, tc.outputs["Object"], scale=1.3, detail=4.0, roughness=0.68, loc=(-700, 220))
    grit = noise_node(ns, lk, tc.outputs["Object"], scale=130.0, detail=6.0, roughness=0.80, loc=(-700, -80))

    cr = color_ramp(ns, lk, wear.outputs["Fac"], [
        (0.22, col_lo),
        (0.55, col_mid),
        (0.84, col_hi),
    ], loc=(-360, 220))
    # Subtle micro-grit modulation (glass beads / quartz aggregate)
    grit_mod = map_range(ns, lk, grit.outputs["Fac"], 0.2, 0.8, 0.93, 1.05, loc=(-360, -40))
    col = mix_rgba(ns, lk, "MULTIPLY", factor=0.70, a_val=cr.outputs["Color"], b_val=grit_mod.outputs["Result"], loc=(-40, 160))
    lk.new(col.outputs[2], bs.inputs["Base Color"])

    r_map = map_range(ns, lk, wear.outputs["Fac"], 0.20, 0.82, r_lo, r_hi, loc=(0, -120))
    lk.new(r_map.outputs["Result"], bs.inputs["Roughness"])
    bs.inputs["Specular IOR Level"].default_value = 0.38

    bp = bump_node(ns, lk, grit.outputs["Fac"], strength=bump_str, distance=bump_dist, loc=(220, -240))
    lk.new(bp.outputs["Normal"], bs.inputs["Normal"])

    set_viewport_color(m, col_mid)
    return m


def build_thirdst_decal(name, filename, description, meter_scale, tags=()):
    m, ns, lk, bs = new_mat(
        name,
        "Roadway & Markings",
        description,
        meter_scale=meter_scale,
        provenance=f"Packed 2K RGBA decal ({filename}) using official Purdue brand palette (#CFB991 Boilermaker Gold, #DDB945 Field Gold, #141517 Black) layered with Object-space anti-slip acrylic micro-relief.",
        roughness_range="0.60-0.74",
        coord_space="UV (decal layout) + Object (campus meters micro-relief)",
        tags=("third_street", "decal", "purdue_branding") + tuple(tags),
    )
    m.surface_render_method = "DITHERED"

    tc = ns.new("ShaderNodeTexCoord"); tc.location = (-980, 0)
    img = load_packed_image(TEX_DIR / filename, colorspace="sRGB", name_override=f"Tex_{name}")
    tex = ns.new("ShaderNodeTexImage"); tex.location = (-660, 220)
    tex.image = img
    tex.extension = "CLIP"
    lk.new(tc.outputs["UV"], tex.inputs["Vector"])

    # Subtle Object-space anti-slip grit & wear so decal sits organically on cycle track
    wear = noise_node(ns, lk, tc.outputs["Object"], scale=1.5, detail=4.0, roughness=0.65, loc=(-660, -100))
    grit = noise_node(ns, lk, tc.outputs["Object"], scale=135.0, detail=6.0, roughness=0.78, loc=(-660, -320))

    wear_mod = map_range(ns, lk, wear.outputs["Fac"], 0.2, 0.85, 0.90, 1.04, loc=(-320, 60))
    col = mix_rgba(ns, lk, "MULTIPLY", factor=0.65, a_val=tex.outputs["Color"], b_val=wear_mod.outputs["Result"], loc=(-40, 180))
    lk.new(col.outputs[2], bs.inputs["Base Color"])
    lk.new(tex.outputs["Alpha"], bs.inputs["Alpha"])

    r_map = map_range(ns, lk, wear.outputs["Fac"], 0.2, 0.85, 0.60, 0.74, loc=(-40, -120))
    lk.new(r_map.outputs["Result"], bs.inputs["Roughness"])
    bs.inputs["Specular IOR Level"].default_value = 0.36

    bp = bump_node(ns, lk, grit.outputs["Fac"], strength=0.22, distance=0.0018, loc=(200, -280))
    lk.new(bp.outputs["Normal"], bs.inputs["Normal"])

    set_viewport_color(m, hex_col("#CFB991"))
    return m


# ---------------------------------------------------------------------------
# CATEGORY 2: CONCRETE & MASONRY HARDSCAPE
# ---------------------------------------------------------------------------

def build_concrete_sidewalk_sawcut_5ft():
    m, ns, lk, bs = new_mat(
        "Mat_Concrete_Sidewalk_Sawcut_5ft",
        "Concrete & Masonry Hardscape",
        "Broom-finished cast-in-place architectural campus sidewalk concrete with exact 1.524 m (5x5 ft) modular expansion/control sawcut joints, subtle slab-to-slab tonal shift, and matte mineral roughness.",
        meter_scale=1.524,
        provenance="Procedural campus-meter PBR calibrated to Purdue architectural sidewalk standard (5x5 ft sawcut joints, street_view_pavement_audit.md).",
        roughness_range="0.82-0.94",
        tags=("concrete", "sidewalk", "sawcut", "5ft"),
    )
    tc = ns.new("ShaderNodeTexCoord"); tc.location = (-1250, 0)

    # Exact 1.524 m x 1.524 m (5 ft x 5 ft) sawcut control-joint grid in campus Object meters
    grid = ns.new("ShaderNodeTexBrick"); grid.location = (-860, 320)
    grid.offset = 0.0
    grid.squash = 1.0
    grid.inputs["Scale"].default_value = 1.0
    grid.inputs["Brick Width"].default_value = 1.524
    grid.inputs["Row Height"].default_value = 1.524
    grid.inputs["Mortar Size"].default_value = 0.013
    grid.inputs["Mortar Smooth"].default_value = 0.009
    grid.inputs["Bias"].default_value = 0.0
    grid.inputs["Color1"].default_value = srgb(0.635, 0.620, 0.582)
    grid.inputs["Color2"].default_value = srgb(0.755, 0.738, 0.698)
    grid.inputs["Mortar"].default_value = srgb(0.28, 0.272, 0.252)
    lk.new(tc.outputs["Object"], grid.inputs["Vector"])

    # Broad weathering & foot-traffic patina across multiple slabs
    macro = noise_node(ns, lk, tc.outputs["Object"], scale=0.38, detail=4.0, roughness=0.65, loc=(-860, -40))
    # Directional fine broom finish lines (stretched along X, dense striations along Y)
    broom_map = ns.new("ShaderNodeMapping"); broom_map.location = (-1040, -280)
    broom_map.inputs["Scale"].default_value = (3.5, 195.0, 3.5)
    lk.new(tc.outputs["Object"], broom_map.inputs["Vector"])
    broom = noise_node(ns, lk, broom_map.outputs["Vector"], scale=1.0, detail=4.0, roughness=0.70, loc=(-820, -280))

    # Fine cement & quartz sand micro-grain
    sand = noise_node(ns, lk, tc.outputs["Object"], scale=68.0, detail=6.0, roughness=0.78, loc=(-820, -500))

    # Modulate slab color with macro weathering & fine sand grain
    macro_mod = map_range(ns, lk, macro.outputs["Fac"], 0.20, 0.82, 0.89, 1.08, loc=(-540, 20))
    sand_mod = map_range(ns, lk, sand.outputs["Fac"], 0.20, 0.80, 0.95, 1.04, loc=(-540, -180))
    c1 = mix_rgba(ns, lk, "MULTIPLY", factor=0.80, a_val=grid.outputs["Color"], b_val=macro_mod.outputs["Result"], loc=(-240, 240))
    c2 = mix_rgba(ns, lk, "MULTIPLY", factor=0.65, a_val=c1.outputs[2], b_val=sand_mod.outputs["Result"], loc=(20, 240))
    lk.new(c2.outputs[2], bs.inputs["Base Color"])

    # Roughness: 0.82-0.94 (strictly matte broom-finished concrete; joints slightly rougher 0.96)
    r_slab = map_range(ns, lk, macro.outputs["Fac"], 0.20, 0.80, 0.82, 0.93, loc=(-240, -80))
    r_fin = mix_rgba(ns, lk, "MIX", factor=grid.outputs["Fac"], a_val=r_slab.outputs["Result"], b_val=(0.96, 0.96, 0.96, 1.0), loc=(40, -80))
    lk.new(r_fin.outputs[2], bs.inputs["Roughness"])
    bs.inputs["Specular IOR Level"].default_value = 0.28

    # Height: crisp recessed 5ft sawcut joint groove + subtle broom drag + cement grain
    # Note: Brick Fac is 1.0 in Mortar, 0.0 on Brick Face -> invert so joints recess downward!
    joint_h = math_node(ns, lk, "SUBTRACT", 1.0, grid.outputs["Fac"], loc=(-440, -380))
    surf_detail = math_node(ns, lk, "ADD",
                            math_node(ns, lk, "MULTIPLY", broom.outputs["Fac"], 0.14, loc=(-520, -500)).outputs["Value"],
                            math_node(ns, lk, "MULTIPLY", sand.outputs["Fac"], 0.10, loc=(-520, -620)).outputs["Value"],
                            loc=(-260, -520))
    h_tot = math_node(ns, lk, "ADD", math_node(ns, lk, "MULTIPLY", joint_h.outputs["Value"], 0.76, loc=(-220, -380)).outputs["Value"], surf_detail.outputs["Value"], loc=(20, -400))
    bp = bump_node(ns, lk, h_tot.outputs["Value"], strength=0.52, distance=0.0075, loc=(240, -320))
    lk.new(bp.outputs["Normal"], bs.inputs["Normal"])

    set_viewport_color(m, srgb(0.69, 0.67, 0.64))
    return m


def build_concrete_curb_weathered():
    m, ns, lk, bs = new_mat(
        "Mat_Concrete_Curb_Weathered",
        "Concrete & Masonry Hardscape",
        "Weathered 6-inch West Lafayette poured concrete curb with winter salt/runoff patina, aggregate pits, and rough matte finish.",
        meter_scale=1.0,
        provenance="Procedural campus-meter PBR calibrated to Purdue street curb masonry.",
        roughness_range="0.84-0.96",
        tags=("concrete", "curb", "weathered"),
    )
    tc = ns.new("ShaderNodeTexCoord"); tc.location = (-1000, 0)
    macro = noise_node(ns, lk, tc.outputs["Object"], scale=0.65, detail=5.0, roughness=0.72, loc=(-720, 260))
    med = noise_node(ns, lk, tc.outputs["Object"], scale=3.8, detail=6.0, roughness=0.75, loc=(-720, 20))
    pits = voronoi_node(ns, lk, tc.outputs["Object"], scale=55.0, feature="F1", randomness=0.95, loc=(-720, -220))
    fine = noise_node(ns, lk, tc.outputs["Object"], scale=85.0, detail=6.0, roughness=0.80, loc=(-720, -440))

    cr = color_ramp(ns, lk, macro.outputs["Fac"], [
        (0.20, srgb(0.45, 0.435, 0.405)),
        (0.55, srgb(0.57, 0.555, 0.522)),
        (0.85, srgb(0.66, 0.645, 0.612)),
    ], loc=(-400, 240))
    med_mod = map_range(ns, lk, med.outputs["Fac"], 0.25, 0.78, 0.86, 1.08, loc=(-400, 0))
    col = mix_rgba(ns, lk, "MULTIPLY", factor=0.80, a_val=cr.outputs["Color"], b_val=med_mod.outputs["Result"], loc=(-80, 180))
    lk.new(col.outputs[2], bs.inputs["Base Color"])

    r_map = map_range(ns, lk, macro.outputs["Fac"], 0.2, 0.85, 0.84, 0.96, loc=(-40, -100))
    lk.new(r_map.outputs["Result"], bs.inputs["Roughness"])
    bs.inputs["Specular IOR Level"].default_value = 0.25

    h = math_node(ns, lk, "ADD",
                  math_node(ns, lk, "MULTIPLY", fine.outputs["Fac"], 0.55, loc=(-360, -340)).outputs["Value"],
                  math_node(ns, lk, "MULTIPLY", pits.outputs["Distance"], 0.45, loc=(-360, -460)).outputs["Value"],
                  loc=(-100, -380))
    bp = bump_node(ns, lk, h.outputs["Value"], strength=0.45, distance=0.0055, loc=(200, -300))
    lk.new(bp.outputs["Normal"], bs.inputs["Normal"])

    set_viewport_color(m, srgb(0.57, 0.55, 0.52))
    return m


def build_concrete_plaza_exposed_agg():
    m, ns, lk, bs = new_mat(
        "Mat_Concrete_Plaza_ExposedAgg",
        "Concrete & Masonry Hardscape",
        "Architectural exposed-aggregate plaza concrete studded with multi-toned warm buff, quartz, tan, and slate river-pebble aggregate.",
        meter_scale=1.0,
        provenance="Procedural campus-meter PBR calibrated to Purdue campus architectural plaza panels.",
        roughness_range="0.78-0.90",
        tags=("concrete", "plaza", "exposed_aggregate"),
    )
    tc = ns.new("ShaderNodeTexCoord"); tc.location = (-1080, 0)
    macro = noise_node(ns, lk, tc.outputs["Object"], scale=0.45, detail=3.0, roughness=0.60, loc=(-800, 320))
    pebbles = voronoi_node(ns, lk, tc.outputs["Object"], scale=54.0, feature="F1", randomness=0.95, loc=(-800, 40))
    pebbles_sm = voronoi_node(ns, lk, tc.outputs["Object"], scale=115.0, feature="F1", randomness=0.95, loc=(-800, -110))
    sand = noise_node(ns, lk, tc.outputs["Object"], scale=95.0, detail=6.0, roughness=0.78, loc=(-800, -260))

    # Rounded pebble mask (center of Voronoi cell = exposed river pebble dome, outer = cement matrix)
    peb_mask1 = map_range(ns, lk, pebbles.outputs["Distance"], 0.16, 0.52, 1.0, 0.0, loc=(-520, -20))
    peb_mask2 = map_range(ns, lk, pebbles_sm.outputs["Distance"], 0.14, 0.44, 0.75, 0.0, loc=(-520, -160))
    peb_mask = math_node(ns, lk, "MAXIMUM", peb_mask1.outputs["Result"], peb_mask2.outputs["Result"], clamp=True, loc=(-320, -60))

    # Multi-toned river stone aggregate colors (high-contrast authentic Midwest river pebble palette)
    peb_cr = color_ramp(ns, lk, pebbles.outputs["Color"], [
        (0.05, srgb(0.22, 0.215, 0.21)),  # dark charcoal slate pebble
        (0.30, srgb(0.50, 0.41, 0.32)),   # warm Indiana tan/ochre river stone
        (0.58, srgb(0.66, 0.61, 0.52)),   # warm buff limestone pebble
        (0.84, srgb(0.83, 0.79, 0.72)),   # pale quartz chip
    ], loc=(-520, 180))

    matrix_cr = color_ramp(ns, lk, macro.outputs["Fac"], [
        (0.2, srgb(0.50, 0.48, 0.44)),
        (0.8, srgb(0.61, 0.59, 0.54)),
    ], loc=(-520, 380))

    col = mix_rgba(ns, lk, "MIX", factor=peb_mask.outputs["Value"], a_val=matrix_cr.outputs["Color"], b_val=peb_cr.outputs["Color"], loc=(-100, 220))
    lk.new(col.outputs[2], bs.inputs["Base Color"])

    # Pebbles slightly smoother (0.74) than matte cement matrix (0.91)
    r_fin = mix_rgba(ns, lk, "MIX", factor=peb_mask.outputs["Value"], a_val=(0.91, 0.91, 0.91, 1.0), b_val=(0.74, 0.74, 0.74, 1.0), loc=(-100, -60))
    lk.new(r_fin.outputs[2], bs.inputs["Roughness"])
    bs.inputs["Specular IOR Level"].default_value = 0.32

    h = math_node(ns, lk, "ADD",
                  math_node(ns, lk, "MULTIPLY", peb_mask.outputs["Value"], 0.78, loc=(-200, -280)).outputs["Value"],
                  math_node(ns, lk, "MULTIPLY", sand.outputs["Fac"], 0.22, loc=(-200, -400)).outputs["Value"],
                  loc=(20, -300))
    bp = bump_node(ns, lk, h.outputs["Value"], strength=0.62, distance=0.006, loc=(220, -280))
    lk.new(bp.outputs["Normal"], bs.inputs["Normal"])

    set_viewport_color(m, srgb(0.62, 0.59, 0.54))
    return m


def build_concrete_bridge_deck():
    m, ns, lk, bs = new_mat(
        "Mat_Concrete_Bridge_Deck",
        "Concrete & Masonry Hardscape",
        "Tined structural bridge deck concrete for Wabash River crossings with traction grooves and traffic-worn patina.",
        meter_scale=1.0,
        provenance="Procedural campus-meter PBR calibrated to INDOT structural bridge deck concrete.",
        roughness_range="0.80-0.93",
        tags=("concrete", "bridge", "deck"),
    )
    tc = ns.new("ShaderNodeTexCoord"); tc.location = (-1040, 0)
    macro = noise_node(ns, lk, tc.outputs["Object"], scale=0.35, detail=4.0, roughness=0.68, loc=(-760, 240))
    fine = noise_node(ns, lk, tc.outputs["Object"], scale=75.0, detail=6.0, roughness=0.78, loc=(-760, -20))

    # Longitudinal tining grooves (~4.0 cm spacing, distinct INDOT traction finish)
    sep = ns.new("ShaderNodeSeparateXYZ"); sep.location = (-840, -280)
    lk.new(tc.outputs["Object"], sep.inputs["Vector"])
    tine_mul = math_node(ns, lk, "MULTIPLY", sep.outputs["Y"], 2.0 * math.pi / 0.042, loc=(-640, -280))
    tine_sin = math_node(ns, lk, "SINE", tine_mul.outputs["Value"], loc=(-460, -280))
    tine_groove = map_range(ns, lk, tine_sin.outputs["Value"], -0.70, 0.15, 0.0, 1.0, loc=(-260, -280))

    cr = color_ramp(ns, lk, macro.outputs["Fac"], [
        (0.20, srgb(0.38, 0.375, 0.362)),
        (0.55, srgb(0.49, 0.482, 0.465)),
        (0.85, srgb(0.58, 0.570, 0.550)),
    ], loc=(-440, 240))
    tine_shade = map_range(ns, lk, tine_groove.outputs["Result"], 0.0, 1.0, 0.80, 1.04, loc=(-40, 80))
    col = mix_rgba(ns, lk, "MULTIPLY", factor=0.85, a_val=cr.outputs["Color"], b_val=tine_shade.outputs["Result"], loc=(160, 200))
    lk.new(col.outputs[2], bs.inputs["Base Color"])

    r_map = map_range(ns, lk, macro.outputs["Fac"], 0.2, 0.85, 0.80, 0.93, loc=(120, -60))
    lk.new(r_map.outputs["Result"], bs.inputs["Roughness"])
    bs.inputs["Specular IOR Level"].default_value = 0.28

    h = math_node(ns, lk, "ADD",
                  math_node(ns, lk, "MULTIPLY", tine_groove.outputs["Result"], 0.55, loc=(-40, -320)).outputs["Value"],
                  math_node(ns, lk, "MULTIPLY", fine.outputs["Fac"], 0.45, loc=(-40, -440)).outputs["Value"],
                  loc=(140, -340))
    bp = bump_node(ns, lk, h.outputs["Value"], strength=0.45, distance=0.004, loc=(300, -300))
    lk.new(bp.outputs["Normal"], bs.inputs["Normal"])

    set_viewport_color(m, srgb(0.50, 0.49, 0.47))
    return m


def build_purdue_brick_paver(name, prefix, tile_m, description, tags=(), rot_z_deg=0.0):
    m, ns, lk, bs = new_mat(
        name,
        "Concrete & Masonry Hardscape",
        description,
        meter_scale=tile_m,
        provenance=f"Packed 2K seamless brick paver PBR ({prefix}) synthesized from Poly Haven CC0 red_brick + brick_wall_001 scans (materials/SOURCES.md), calibrated to Purdue clay pavers with Object-space campus-meter BOX projection and macro breakup.",
        roughness_range="0.74-0.96",
        tags=("brick", "paver", "masonry", "packed_pbr") + tuple(tags),
    )
    tc = ns.new("ShaderNodeTexCoord"); tc.location = (-1180, 0)
    mp = ns.new("ShaderNodeMapping"); mp.location = (-960, 120)
    inv = 1.0 / float(tile_m)
    mp.inputs["Scale"].default_value = (inv, inv, inv)
    if abs(rot_z_deg) > 1e-4:
        mp.inputs["Rotation"].default_value = (0.0, 0.0, math.radians(rot_z_deg))
    lk.new(tc.outputs["Object"], mp.inputs["Vector"])

    img_d = load_packed_image(TEX_DIR / f"{prefix}_diffuse.jpg", "sRGB", f"Tex_{name}_Diffuse")
    img_r = load_packed_image(TEX_DIR / f"{prefix}_rough.jpg", "Non-Color", f"Tex_{name}_Rough")
    img_h = load_packed_image(TEX_DIR / f"{prefix}_height.png", "Non-Color", f"Tex_{name}_Height")

    def img_box(im, loc):
        t = ns.new("ShaderNodeTexImage"); t.location = loc
        t.image = im
        t.projection = "BOX"
        t.projection_blend = 0.10
        t.extension = "REPEAT"
        lk.new(mp.outputs["Vector"], t.inputs["Vector"])
        return t

    td = img_box(img_d, (-640, 320))
    tr = img_box(img_r, (-640, 0))
    th = img_box(img_h, (-640, -320))

    # Campus-scale Object-space macro weather variation (eliminates visible repetition over 50 m plazas!)
    macro = noise_node(ns, lk, tc.outputs["Object"], scale=0.16, detail=3.0, roughness=0.62, loc=(-640, -600))
    macro_val = map_range(ns, lk, macro.outputs["Fac"], 0.22, 0.78, 0.88, 1.10, loc=(-300, 120))
    col_out = mix_rgba(ns, lk, "MULTIPLY", factor=0.80, a_val=td.outputs["Color"], b_val=macro_val.outputs["Result"], loc=(20, 260))
    lk.new(col_out.outputs[2], bs.inputs["Base Color"])

    # Calibrated matte clay + rough sand mortar roughness with subtle macro shift
    r_shift = map_range(ns, lk, macro.outputs["Fac"], 0.20, 0.80, -0.04, 0.04, loc=(-300, -100))
    r_add = math_node(ns, lk, "ADD", tr.outputs["Color"], r_shift.outputs["Result"], clamp=True, loc=(40, -40))
    lk.new(r_add.outputs["Value"], bs.inputs["Roughness"])
    bs.inputs["Specular IOR Level"].default_value = 0.30

    # UV-free Object-space Bump driven by packed 2K height map (works identically on planes, curbs, spheres, OSM meshes!)
    bp = bump_node(ns, lk, th.outputs["Color"], strength=0.65, distance=0.0085, loc=(220, -300))
    lk.new(bp.outputs["Normal"], bs.inputs["Normal"])

    set_viewport_color(m, srgb(0.55, 0.25, 0.18))
    return m


def build_limestone_bedford_dressed():
    m, ns, lk, bs = new_mat(
        "Mat_Limestone_Bedford_Dressed",
        "Concrete & Masonry Hardscape",
        "Variegated warm Indiana Bedford oolitic limestone dressed coping with subtle sedimentary veining and honed matte-satin mineral finish.",
        meter_scale=1.0,
        provenance="Procedural campus-meter PBR calibrated to Indiana Bedford limestone architectural coping (WALC, Hovde, Engineering Mall seatwalls).",
        roughness_range="0.68-0.82",
        tags=("limestone", "bedford", "dressed", "coping"),
    )
    tc = ns.new("ShaderNodeTexCoord"); tc.location = (-1120, 0)

    # Sedimentary bedding strata (stretched horizontally)
    strata_map = ns.new("ShaderNodeMapping"); strata_map.location = (-900, 260)
    strata_map.inputs["Scale"].default_value = (0.75, 0.75, 3.2)
    lk.new(tc.outputs["Object"], strata_map.inputs["Vector"])
    strata = noise_node(ns, lk, strata_map.outputs["Vector"], scale=1.4, detail=6.0, roughness=0.65, distortion=0.45, loc=(-660, 260))

    # Oolitic fossil micro-pitting & grain
    oolite = voronoi_node(ns, lk, tc.outputs["Object"], scale=95.0, feature="F1", randomness=0.95, loc=(-660, -20))
    fine = noise_node(ns, lk, tc.outputs["Object"], scale=60.0, detail=5.0, roughness=0.72, loc=(-660, -260))

    # Warm cream / Indiana buff / soft silver-gray variegation (distinctive Bedford limestone strata)
    cr = color_ramp(ns, lk, strata.outputs["Fac"], [
        (0.22, srgb(0.61, 0.585, 0.525)),  # cool Indiana buff-gray vein
        (0.48, srgb(0.76, 0.72, 0.630)),   # classic Bedford warm cream-buff
        (0.74, srgb(0.84, 0.79, 0.695)),   # sunlit honed warm cream
        (0.90, srgb(0.69, 0.635, 0.545)),  # warm ochre mineral streak
    ], loc=(-340, 260))
    pit_mod = map_range(ns, lk, oolite.outputs["Distance"], 0.0, 0.45, 0.94, 1.03, loc=(-340, -20))
    col = mix_rgba(ns, lk, "MULTIPLY", factor=0.70, a_val=cr.outputs["Color"], b_val=pit_mod.outputs["Result"], loc=(20, 220))
    lk.new(col.outputs[2], bs.inputs["Base Color"])

    r_map = map_range(ns, lk, strata.outputs["Fac"], 0.2, 0.85, 0.68, 0.82, loc=(20, -60))
    lk.new(r_map.outputs["Result"], bs.inputs["Roughness"])
    bs.inputs["Specular IOR Level"].default_value = 0.34

    h = math_node(ns, lk, "ADD",
                  math_node(ns, lk, "MULTIPLY", fine.outputs["Fac"], 0.55, loc=(-280, -260)).outputs["Value"],
                  math_node(ns, lk, "MULTIPLY", oolite.outputs["Distance"], 0.45, loc=(-280, -380)).outputs["Value"],
                  loc=(-20, -300))
    bp = bump_node(ns, lk, h.outputs["Value"], strength=0.26, distance=0.0028, loc=(220, -280))
    lk.new(bp.outputs["Normal"], bs.inputs["Normal"])

    set_viewport_color(m, srgb(0.78, 0.74, 0.65))
    return m


def build_limestone_bedford_splitface():
    m, ns, lk, bs = new_mat(
        "Mat_Limestone_Bedford_SplitFace",
        "Concrete & Masonry Hardscape",
        "Rough-hewn split-face Indiana Bedford limestone ashlar veneer for tiered seatwalls and gateway piers with bold cleft rock relief.",
        meter_scale=0.60,
        provenance="Procedural campus-meter PBR calibrated to Purdue split-face Bedford limestone seatwalls & gateway piers.",
        roughness_range="0.80-0.94",
        tags=("limestone", "bedford", "splitface", "seatwall"),
    )
    tc = ns.new("ShaderNodeTexCoord"); tc.location = (-1220, 0)

    # Coursed ashlar block layout (0.64 m x 0.22 m courses) with true horizontal courses on BOTH
    # vertical seatwall/pier faces (X+Y horizontal, Z vertical) AND horizontal preview faces (X, Y)!
    geo = ns.new("ShaderNodeNewGeometry"); geo.location = (-1380, 440)
    sep_n = ns.new("ShaderNodeSeparateXYZ"); sep_n.location = (-1200, 440)
    lk.new(geo.outputs["Normal"], sep_n.inputs["Vector"])
    abs_nz = math_node(ns, lk, "ABSOLUTE", sep_n.outputs["Z"], loc=(-1040, 440))
    is_horiz_face = math_node(ns, lk, "GREATER_THAN", abs_nz.outputs["Value"], 0.7, loc=(-880, 440))

    sep_o = ns.new("ShaderNodeSeparateXYZ"); sep_o.location = (-1200, 240)
    lk.new(tc.outputs["Object"], sep_o.inputs["Vector"])
    wall_u = math_node(ns, lk, "ADD", sep_o.outputs["X"], sep_o.outputs["Y"], loc=(-1020, 260))
    comb_wall = ns.new("ShaderNodeCombineXYZ"); comb_wall.location = (-860, 260)
    lk.new(wall_u.outputs["Value"], comb_wall.inputs["X"])
    lk.new(sep_o.outputs["Z"], comb_wall.inputs["Y"])
    comb_wall.inputs["Z"].default_value = 0.0

    # Select wall-coursing vector (X+Y, Z) on vertical walls, or (X, Y) on horizontal tiles
    proj_vec = ns.new("ShaderNodeMix"); proj_vec.data_type = "VECTOR"; proj_vec.location = (-680, 320)
    lk.new(is_horiz_face.outputs["Value"], proj_vec.inputs[0])
    lk.new(comb_wall.outputs["Vector"], proj_vec.inputs[4])
    lk.new(tc.outputs["Object"], proj_vec.inputs[5])

    ashlar = ns.new("ShaderNodeTexBrick"); ashlar.location = (-440, 340)
    ashlar.offset = 0.5
    ashlar.inputs["Scale"].default_value = 1.0
    ashlar.inputs["Brick Width"].default_value = 0.64
    ashlar.inputs["Row Height"].default_value = 0.22
    ashlar.inputs["Mortar Size"].default_value = 0.014
    ashlar.inputs["Mortar Smooth"].default_value = 0.012
    ashlar.inputs["Color1"].default_value = srgb(0.56, 0.525, 0.455)
    ashlar.inputs["Color2"].default_value = srgb(0.79, 0.742, 0.650)
    ashlar.inputs["Mortar"].default_value = srgb(0.42, 0.402, 0.368)
    # Stronger hand-cleft edge warp so split-face courses never look like flat subway tile
    edge_n = noise_node(ns, lk, tc.outputs["Object"], scale=7.5, detail=6.0, roughness=0.76, loc=(-880, 60))
    warped_co = mix_rgba(ns, lk, "MIX", factor=0.032, a_val=proj_vec.outputs[1], b_val=edge_n.outputs["Color"], loc=(-620, 140))
    lk.new(warped_co.outputs[2], ashlar.inputs["Vector"])

    # Heavy fractured cleft-rock face relief + quarry strata
    cleft_macro = noise_node(ns, lk, tc.outputs["Object"], scale=4.8, detail=9.0, roughness=0.78, distortion=0.42, loc=(-860, -80))
    cleft_vor = voronoi_node(ns, lk, tc.outputs["Object"], scale=12.0, feature="F1", randomness=0.95, loc=(-860, -240))
    cleft_fine = noise_node(ns, lk, tc.outputs["Object"], scale=34.0, detail=7.0, roughness=0.82, loc=(-860, -400))

    cleft_shade = map_range(ns, lk, cleft_macro.outputs["Fac"], 0.22, 0.80, 0.68, 1.18, loc=(-520, 100))
    col = mix_rgba(ns, lk, "MULTIPLY", factor=0.90, a_val=ashlar.outputs["Color"], b_val=cleft_shade.outputs["Result"], loc=(-160, 220))
    lk.new(col.outputs[2], bs.inputs["Base Color"])

    r_map = map_range(ns, lk, cleft_macro.outputs["Fac"], 0.2, 0.85, 0.82, 0.95, loc=(-120, -60))
    lk.new(r_map.outputs["Result"], bs.inputs["Roughness"])
    bs.inputs["Specular IOR Level"].default_value = 0.26

    # Recessed mortar joints + bold multi-scale split-face rock cleavage
    block_elev = math_node(ns, lk, "SUBTRACT", 1.0, ashlar.outputs["Fac"], loc=(-520, -200))
    rock_r1 = math_node(ns, lk, "ADD",
                        math_node(ns, lk, "MULTIPLY", cleft_macro.outputs["Fac"], 0.55, loc=(-540, -340)).outputs["Value"],
                        math_node(ns, lk, "MULTIPLY", cleft_vor.outputs["Distance"], 0.25, loc=(-540, -460)).outputs["Value"],
                        loc=(-340, -360))
    rock_relief = math_node(ns, lk, "ADD", rock_r1.outputs["Value"],
                            math_node(ns, lk, "MULTIPLY", cleft_fine.outputs["Fac"], 0.20, loc=(-540, -560)).outputs["Value"],
                            loc=(-180, -400))
    h_tot = math_node(ns, lk, "MULTIPLY", block_elev.outputs["Value"], rock_relief.outputs["Value"], loc=(20, -340))
    bp = bump_node(ns, lk, h_tot.outputs["Value"], strength=0.86, distance=0.026, loc=(220, -300))
    lk.new(bp.outputs["Normal"], bs.inputs["Normal"])

    set_viewport_color(m, srgb(0.71, 0.67, 0.59))
    return m


def build_granite_plaza_dark():
    m, ns, lk, bs = new_mat(
        "Mat_Granite_Plaza_Dark",
        "Concrete & Masonry Hardscape",
        "Flamed dark charcoal architectural plaza granite with crystalline quartz/feldspar/biotite speckle and thermal micro-relief.",
        meter_scale=1.0,
        provenance="Procedural campus-meter PBR calibrated to Bell Tower Plaza concentric dark granite bands & bollards.",
        roughness_range="0.56-0.74",
        tags=("granite", "plaza", "stone", "dark"),
    )
    tc = ns.new("ShaderNodeTexCoord"); tc.location = (-1040, 0)
    macro = noise_node(ns, lk, tc.outputs["Object"], scale=0.8, detail=3.0, roughness=0.60, loc=(-760, 280))
    cryst1 = voronoi_node(ns, lk, tc.outputs["Object"], scale=145.0, feature="F1", randomness=0.95, loc=(-760, 40))
    cryst2 = voronoi_node(ns, lk, tc.outputs["Object"], scale=290.0, feature="F1", randomness=0.95, loc=(-760, -200))

    # Salt-and-pepper mineral crystal tones (dark biotite + mid charcoal + pale quartz glints)
    c1_cr = color_ramp(ns, lk, cryst1.outputs["Color"], [
        (0.0, srgb(0.11, 0.115, 0.122)),
        (0.55, srgb(0.20, 0.205, 0.215)),
        (0.84, srgb(0.32, 0.325, 0.335)),
        (0.95, srgb(0.52, 0.52, 0.51)),
    ], loc=(-440, 120))
    c2_cr = color_ramp(ns, lk, cryst2.outputs["Color"], [
        (0.0, srgb(0.13, 0.135, 0.14)),
        (0.75, srgb(0.24, 0.245, 0.252)),
        (0.94, srgb(0.46, 0.46, 0.45)),
    ], loc=(-440, -140))

    col_sp = mix_rgba(ns, lk, "MIX", factor=0.45, a_val=c1_cr.outputs["Color"], b_val=c2_cr.outputs["Color"], loc=(-140, 160))
    mac_mod = map_range(ns, lk, macro.outputs["Fac"], 0.2, 0.8, 0.90, 1.08, loc=(-440, 320))
    col_fin = mix_rgba(ns, lk, "MULTIPLY", factor=0.70, a_val=col_sp.outputs[2], b_val=mac_mod.outputs["Result"], loc=(120, 180))
    lk.new(col_fin.outputs[2], bs.inputs["Base Color"])

    # Subtle mineral specular variation across mica/quartz facets
    r_map = map_range(ns, lk, cryst1.outputs["Color"], 0.0, 1.0, 0.56, 0.74, loc=(80, -80))
    lk.new(r_map.outputs["Result"], bs.inputs["Roughness"])
    bs.inputs["Specular IOR Level"].default_value = 0.42

    bp = bump_node(ns, lk, cryst1.outputs["Distance"], strength=0.34, distance=0.0028, loc=(240, -280))
    lk.new(bp.outputs["Normal"], bs.inputs["Normal"])

    set_viewport_color(m, srgb(0.22, 0.225, 0.235))
    return m


# ---------------------------------------------------------------------------
# CATEGORY 3: TURF, SOIL & WATER
# ---------------------------------------------------------------------------

def build_turf_midwest_lush():
    m, ns, lk, bs = new_mat(
        "Mat_Turf_Midwest_Lush",
        "Turf, Soil & Water",
        "Calibrated lush spring/summer Midwest campus mowed Kentucky bluegrass/fescue lawn with multi-scale organic color breakup, subtle clover/thatch nuance, and fine blade micro-bump (fixes v1 desaturated brown turf).",
        meter_scale=1.0,
        provenance="Procedural campus-meter PBR calibrated against Purdue Memorial Mall & Engineering Mall spring/summer lawn references (resolving foliage_evaluation.md brown-turf defect).",
        roughness_range="0.82-0.93",
        tags=("turf", "grass", "lawn", "midwest", "lush"),
    )
    tc = ns.new("ShaderNodeTexCoord"); tc.location = (-1200, 0)

    # 3-scale organic turf architecture in campus meters
    macro = noise_node(ns, lk, tc.outputs["Object"], scale=0.22, detail=3.0, roughness=0.60, loc=(-900, 320))
    clump = noise_node(ns, lk, tc.outputs["Object"], scale=2.6, detail=5.0, roughness=0.72, loc=(-900, 80))
    blades = noise_node(ns, lk, tc.outputs["Object"], scale=54.0, detail=8.0, roughness=0.85, loc=(-900, -180))
    micro_v = voronoi_node(ns, lk, tc.outputs["Object"], scale=85.0, feature="F1", randomness=0.95, loc=(-900, -420))

    # Rich, photographic Midwest spring/summer Kentucky bluegrass green (grounded natural chlorophyll — never brown, never neon)
    clump_cr = color_ramp(ns, lk, clump.outputs["Fac"], [
        (0.18, srgb(0.17, 0.31, 0.105)),  # deep shaded lush green
        (0.50, srgb(0.24, 0.43, 0.145)),  # core healthy Midwest campus lawn
        (0.78, srgb(0.32, 0.51, 0.185)),  # sunlit fresh green blade tips
        (0.93, srgb(0.38, 0.50, 0.205)),  # subtle warm clover/sunlit thatch accent
    ], loc=(-560, 120))

    # Fine blade-level luminance contrast + tiny subtle natural thatch shadow
    blade_cr = color_ramp(ns, lk, blades.outputs["Fac"], [
        (0.22, srgb(0.135, 0.255, 0.082)),
        (0.58, srgb(0.255, 0.455, 0.150)),
        (0.88, srgb(0.365, 0.555, 0.205)),
    ], loc=(-560, -160))

    c_mix = mix_rgba(ns, lk, "MIX", factor=0.45, a_val=clump_cr.outputs["Color"], b_val=blade_cr.outputs["Color"], loc=(-220, 160))

    # Broad 5-10 m soil-moisture / sun-patch natural variation
    mac_mod = map_range(ns, lk, macro.outputs["Fac"], 0.22, 0.80, 0.86, 1.12, loc=(-560, 340))
    c_fin = mix_rgba(ns, lk, "MULTIPLY", factor=0.80, a_val=c_mix.outputs[2], b_val=mac_mod.outputs["Result"], loc=(80, 200))
    lk.new(c_fin.outputs[2], bs.inputs["Base Color"])

    r_map = map_range(ns, lk, clump.outputs["Fac"], 0.2, 0.85, 0.82, 0.93, loc=(60, -40))
    lk.new(r_map.outputs["Result"], bs.inputs["Roughness"])
    bs.inputs["Specular IOR Level"].default_value = 0.22
    # Subtle grazing velvet sheen of real sunlit lawn blades
    bs.inputs["Sheen Weight"].default_value = 0.16
    bs.inputs["Sheen Roughness"].default_value = 0.65
    bs.inputs["Sheen Tint"].default_value = srgb(0.46, 0.68, 0.26)

    h = math_node(ns, lk, "ADD",
                  math_node(ns, lk, "MULTIPLY", blades.outputs["Fac"], 0.65, loc=(-460, -340)).outputs["Value"],
                  math_node(ns, lk, "MULTIPLY", micro_v.outputs["Distance"], 0.35, loc=(-460, -460)).outputs["Value"],
                  loc=(-160, -360))
    bp = bump_node(ns, lk, h.outputs["Value"], strength=0.56, distance=0.018, loc=(220, -300))
    lk.new(bp.outputs["Normal"], bs.inputs["Normal"])

    set_viewport_color(m, srgb(0.28, 0.50, 0.16))
    return m


def build_turf_athletic_striped():
    m, ns, lk, bs = new_mat(
        "Mat_Turf_Athletic_Striped",
        "Turf, Soil & Water",
        "Manicured Ross-Ade / intramural athletic field turf with exact 4.572 m (5-yard) alternating mow-stripe reflectance bands.",
        meter_scale=4.572,
        provenance="Procedural campus-meter PBR calibrated to NCAA 5-yard (4.572 m) mowed athletic turf stripes.",
        roughness_range="0.76-0.90",
        tags=("turf", "athletic", "striped", "ross_ade"),
    )
    tc = ns.new("ShaderNodeTexCoord"); tc.location = (-1250, 0)

    # Exact 4.572 m (5.0 yard) alternating mow-stripe mask along campus X
    # Phase aligned to 2.00 m so 5-yd mow seams read cleanly across standard campus fields & metric swatches
    sep = ns.new("ShaderNodeSeparateXYZ"); sep.location = (-1040, 340)
    lk.new(tc.outputs["Object"], sep.inputs["Vector"])
    x_off = math_node(ns, lk, "ADD", sep.outputs["X"], -2.00, loc=(-900, 340))
    mul_k = math_node(ns, lk, "MULTIPLY", x_off.outputs["Value"], math.pi / 4.572, loc=(-760, 340))
    sin_s = math_node(ns, lk, "SINE", mul_k.outputs["Value"], loc=(-580, 340))
    # Crisp mower-edge transition
    stripe_mask = map_range(ns, lk, sin_s.outputs["Value"], -0.14, 0.14, 0.0, 1.0, loc=(-380, 340))

    blades = noise_node(ns, lk, tc.outputs["Object"], scale=62.0, detail=7.0, roughness=0.82, loc=(-960, -100))
    subtle_wear = noise_node(ns, lk, tc.outputs["Object"], scale=0.32, detail=3.0, roughness=0.60, loc=(-960, -340))

    # Dark mow band (bent toward viewer) vs bright sunlit mow band (bent away from viewer)
    dark_band = color_ramp(ns, lk, blades.outputs["Fac"], [
        (0.20, srgb(0.135, 0.305, 0.090)),
        (0.80, srgb(0.210, 0.405, 0.125)),
    ], loc=(-580, 80))
    light_band = color_ramp(ns, lk, blades.outputs["Fac"], [
        (0.20, srgb(0.230, 0.440, 0.140)),
        (0.80, srgb(0.325, 0.535, 0.175)),
    ], loc=(-580, -140))

    col_st = mix_rgba(ns, lk, "MIX", factor=stripe_mask.outputs["Result"], a_val=dark_band.outputs["Color"], b_val=light_band.outputs["Color"], loc=(-160, 180))
    wear_mod = map_range(ns, lk, subtle_wear.outputs["Fac"], 0.2, 0.85, 0.92, 1.06, loc=(-580, -340))
    col_fin = mix_rgba(ns, lk, "MULTIPLY", factor=0.65, a_val=col_st.outputs[2], b_val=wear_mod.outputs["Result"], loc=(120, 180))
    lk.new(col_fin.outputs[2], bs.inputs["Base Color"])

    # Slight roughness contrast between light-reflecting and dark mow bands
    r_st = mix_rgba(ns, lk, "MIX", factor=stripe_mask.outputs["Result"], a_val=(0.88, 0.88, 0.88, 1.0), b_val=(0.78, 0.78, 0.78, 1.0), loc=(80, -60))
    lk.new(r_st.outputs[2], bs.inputs["Roughness"])
    bs.inputs["Specular IOR Level"].default_value = 0.25
    bs.inputs["Sheen Weight"].default_value = 0.18
    bs.inputs["Sheen Roughness"].default_value = 0.60

    bp = bump_node(ns, lk, blades.outputs["Fac"], strength=0.45, distance=0.012, loc=(240, -280))
    lk.new(bp.outputs["Normal"], bs.inputs["Normal"])

    set_viewport_color(m, srgb(0.26, 0.52, 0.16))
    return m


def build_mulch_hardwood_dark():
    m, ns, lk, bs = new_mat(
        "Mat_Mulch_Hardwood_Dark",
        "Turf, Soil & Water",
        "Dark shredded Midwest hardwood bark mulch for campus tree rings and planting beds with rich organic fiber relief.",
        meter_scale=1.0,
        provenance="Procedural campus-meter PBR calibrated to Purdue Arboretum shredded hardwood tree-ring mulch.",
        roughness_range="0.88-0.97",
        tags=("mulch", "bark", "planting_bed"),
    )
    tc = ns.new("ShaderNodeTexCoord"); tc.location = (-1100, 0)

    # Shredded wood chips & fibers (two rotated anisotropic Voronoi/Noise fields)
    m1 = ns.new("ShaderNodeMapping"); m1.location = (-880, 220)
    m1.inputs["Scale"].default_value = (14.0, 42.0, 22.0)
    lk.new(tc.outputs["Object"], m1.inputs["Vector"])
    chips1 = voronoi_node(ns, lk, m1.outputs["Vector"], scale=1.0, feature="F1", randomness=0.95, loc=(-640, 220))

    m2 = ns.new("ShaderNodeMapping"); m2.location = (-880, -80)
    m2.inputs["Rotation"].default_value = (0.0, 0.0, 0.95)
    m2.inputs["Scale"].default_value = (16.0, 46.0, 24.0)
    lk.new(tc.outputs["Object"], m2.inputs["Vector"])
    chips2 = voronoi_node(ns, lk, m2.outputs["Vector"], scale=1.0, feature="F1", randomness=0.95, loc=(-640, -80))

    fibers = noise_node(ns, lk, tc.outputs["Object"], scale=55.0, detail=7.0, roughness=0.82, loc=(-640, -340))

    chip_mix = math_node(ns, lk, "MINIMUM", chips1.outputs["Distance"], chips2.outputs["Distance"], loc=(-380, 60))
    cr = color_ramp(ns, lk, chips1.outputs["Color"], [
        (0.0, srgb(0.14, 0.095, 0.065)),  # deep espresso damp bark
        (0.45, srgb(0.22, 0.148, 0.100)), # rich dark hardwood brown
        (0.80, srgb(0.30, 0.205, 0.138)), # weathered mid-brown bark
        (0.95, srgb(0.39, 0.285, 0.195)), # occasional pale inner wood splinter
    ], loc=(-380, 260))

    crev_ao = map_range(ns, lk, chip_mix.outputs["Value"], 0.05, 0.65, 1.05, 0.58, loc=(-140, 40))
    col = mix_rgba(ns, lk, "MULTIPLY", factor=0.85, a_val=cr.outputs["Color"], b_val=crev_ao.outputs["Result"], loc=(120, 200))
    lk.new(col.outputs[2], bs.inputs["Base Color"])

    r_map = map_range(ns, lk, fibers.outputs["Fac"], 0.2, 0.85, 0.88, 0.97, loc=(100, -40))
    lk.new(r_map.outputs["Result"], bs.inputs["Roughness"])
    bs.inputs["Specular IOR Level"].default_value = 0.20

    h = math_node(ns, lk, "ADD",
                  math_node(ns, lk, "MULTIPLY", math_node(ns, lk, "SUBTRACT", 1.0, chip_mix.outputs["Value"], loc=(-220, -240)).outputs["Value"], 0.70, loc=(-60, -240)).outputs["Value"],
                  math_node(ns, lk, "MULTIPLY", fibers.outputs["Fac"], 0.30, loc=(-220, -380)).outputs["Value"],
                  loc=(100, -300))
    bp = bump_node(ns, lk, h.outputs["Value"], strength=0.72, distance=0.022, loc=(260, -300))
    lk.new(bp.outputs["Normal"], bs.inputs["Normal"])

    set_viewport_color(m, srgb(0.22, 0.15, 0.10))
    return m


def build_soil_bioswale_damp():
    m, ns, lk, bs = new_mat(
        "Mat_Soil_Bioswale_Damp",
        "Turf, Soil & Water",
        "Damp dark organic bioretention rain-garden soil for sunken campus bioswales with loamy crumb structure and damp micro-pocket roughness.",
        meter_scale=1.0,
        provenance="Procedural campus-meter PBR calibrated to WALC & Third Street sunken bioretention basins.",
        roughness_range="0.68-0.92",
        tags=("soil", "bioswale", "rain_garden", "damp"),
    )
    tc = ns.new("ShaderNodeTexCoord"); tc.location = (-1040, 0)
    damp = noise_node(ns, lk, tc.outputs["Object"], scale=0.85, detail=4.0, roughness=0.65, loc=(-760, 260))
    clods = noise_node(ns, lk, tc.outputs["Object"], scale=16.0, detail=7.0, roughness=0.80, loc=(-760, 0))
    grit = noise_node(ns, lk, tc.outputs["Object"], scale=90.0, detail=6.0, roughness=0.82, loc=(-760, -240))

    cr = color_ramp(ns, lk, damp.outputs["Fac"], [
        (0.22, srgb(0.145, 0.115, 0.092)),  # dark damp humus silt
        (0.55, srgb(0.215, 0.172, 0.138)),  # rich Midwest loam
        (0.84, srgb(0.285, 0.232, 0.185)),  # slightly drier crest
    ], loc=(-440, 240))
    clod_mod = map_range(ns, lk, clods.outputs["Fac"], 0.2, 0.85, 0.80, 1.15, loc=(-440, 0))
    col = mix_rgba(ns, lk, "MULTIPLY", factor=0.85, a_val=cr.outputs["Color"], b_val=clod_mod.outputs["Result"], loc=(-100, 180))
    lk.new(col.outputs[2], bs.inputs["Base Color"])

    # Damp darker pockets have noticeably lower roughness (0.68) vs drier crests (0.92)
    r_map = map_range(ns, lk, damp.outputs["Fac"], 0.22, 0.82, 0.68, 0.92, loc=(-60, -80))
    lk.new(r_map.outputs["Result"], bs.inputs["Roughness"])
    bs.inputs["Specular IOR Level"].default_value = 0.34

    h = math_node(ns, lk, "ADD",
                  math_node(ns, lk, "MULTIPLY", clods.outputs["Fac"], 0.65, loc=(-360, -260)).outputs["Value"],
                  math_node(ns, lk, "MULTIPLY", grit.outputs["Fac"], 0.35, loc=(-360, -380)).outputs["Value"],
                  loc=(-80, -300))
    bp = bump_node(ns, lk, h.outputs["Value"], strength=0.62, distance=0.016, loc=(200, -300))
    lk.new(bp.outputs["Normal"], bs.inputs["Normal"])

    set_viewport_color(m, srgb(0.21, 0.17, 0.13))
    return m


def build_gravel_riverstone_bioswale():
    m, ns, lk, bs = new_mat(
        "Mat_Gravel_RiverStone_Bioswale",
        "Turf, Soil & Water",
        "Rounded Midwest river-stone drainage cobbles and gravel for campus bioswale check dams and stormwater inlets.",
        meter_scale=1.0,
        provenance="Procedural campus-meter PBR calibrated to Purdue stormwater bioswale river cobble.",
        roughness_range="0.58-0.82",
        tags=("gravel", "river_stone", "bioswale", "cobble"),
    )
    tc = ns.new("ShaderNodeTexCoord"); tc.location = (-1140, 0)
    warp_n = noise_node(ns, lk, tc.outputs["Object"], scale=9.0, detail=4.0, roughness=0.65, loc=(-920, -200))
    warped = mix_rgba(ns, lk, "MIX", factor=0.025, a_val=tc.outputs["Object"], b_val=warp_n.outputs["Color"], loc=(-860, 120))
    # Tightly packed rounded Midwest river cobbles using Voronoi F1 (color) + DISTANCE_TO_EDGE (interlocking crevices!)
    cobble_f1 = voronoi_node(ns, lk, warped.outputs[2], scale=14.5, feature="F1", randomness=0.92, loc=(-620, 220))
    cobble_edge = voronoi_node(ns, lk, warped.outputs[2], scale=14.5, feature="DISTANCE_TO_EDGE", randomness=0.92, loc=(-620, -40))
    micro = noise_node(ns, lk, tc.outputs["Object"], scale=85.0, detail=5.0, roughness=0.75, loc=(-620, -300))

    # Rounded cobble dome rising tightly from narrow interlocking crevices (zero dark empty background!)
    stone_dome = map_range(ns, lk, cobble_edge.outputs["Distance"], 0.015, 0.24, 0.0, 1.0, loc=(-340, -40))

    # Natural multi-colored Wabash/glacial river stone palette
    stone_cr = color_ramp(ns, lk, cobble_f1.outputs["Color"], [
        (0.05, srgb(0.28, 0.29, 0.30)),  # dark basalt/slate cobble
        (0.28, srgb(0.47, 0.44, 0.40)),  # river gray-taupe
        (0.54, srgb(0.61, 0.56, 0.47)),  # warm Indiana buff limestone cobble
        (0.76, srgb(0.65, 0.53, 0.43)),  # warm granite rose-tan
        (0.94, srgb(0.74, 0.71, 0.65)),  # pale quartz pebble
    ], loc=(-340, 220))

    # Subtle shaded sandy crevices between tightly packed cobbles
    col = mix_rgba(ns, lk, "MIX", factor=stone_dome.outputs["Result"], a_val=srgb(0.16, 0.145, 0.130), b_val=stone_cr.outputs["Color"], loc=(-20, 180))
    lk.new(col.outputs[2], bs.inputs["Base Color"])

    # Smooth water-tumbled stones (0.56-0.76) vs rougher interstitial sand/shadow (0.90)
    r_stone = map_range(ns, lk, cobble_f1.outputs["Color"], 0.0, 1.0, 0.56, 0.76, loc=(-240, -220))
    r_fin = mix_rgba(ns, lk, "MIX", factor=stone_dome.outputs["Result"], a_val=(0.90, 0.90, 0.90, 1.0), b_val=r_stone.outputs["Result"], loc=(20, -100))
    lk.new(r_fin.outputs[2], bs.inputs["Roughness"])
    bs.inputs["Specular IOR Level"].default_value = 0.42

    h = math_node(ns, lk, "ADD",
                  math_node(ns, lk, "MULTIPLY", stone_dome.outputs["Result"], 0.85, loc=(-120, -300)).outputs["Value"],
                  math_node(ns, lk, "MULTIPLY", micro.outputs["Fac"], 0.15, loc=(-120, -420)).outputs["Value"],
                  loc=(80, -320))
    bp = bump_node(ns, lk, h.outputs["Value"], strength=0.78, distance=0.030, loc=(260, -300))
    lk.new(bp.outputs["Normal"], bs.inputs["Normal"])

    set_viewport_color(m, srgb(0.52, 0.49, 0.44))
    return m


def build_water_wabash_river():
    m, ns, lk, bs = new_mat(
        "Mat_Water_Wabash_River",
        "Turf, Soil & Water",
        "Realistic Midwest Wabash River water surface with authentic turbid muddy-olive-teal color, Fresnel reflections (IOR 1.333), and anisotropic flow ripples.",
        meter_scale=1.0,
        provenance="Procedural campus-meter PBR calibrated to Wabash River West Lafayette turbidity & surface wave optics.",
        roughness_range="0.04-0.09",
        tags=("water", "river", "wabash"),
    )
    tc = ns.new("ShaderNodeTexCoord"); tc.location = (-1140, 0)

    # Broad silt/depth color variation
    silt = noise_node(ns, lk, tc.outputs["Object"], scale=0.14, detail=3.0, roughness=0.58, loc=(-860, 280))

    # Multi-scale anisotropic flow ripples (elongated along river current)
    flow_map1 = ns.new("ShaderNodeMapping"); flow_map1.location = (-920, -20)
    flow_map1.inputs["Scale"].default_value = (0.55, 2.2, 0.55)
    lk.new(tc.outputs["Object"], flow_map1.inputs["Vector"])
    rip1 = noise_node(ns, lk, flow_map1.outputs["Vector"], scale=1.8, detail=5.0, roughness=0.55, distortion=0.35, loc=(-680, -20))

    flow_map2 = ns.new("ShaderNodeMapping"); flow_map2.location = (-920, -280)
    flow_map2.inputs["Scale"].default_value = (2.8, 7.5, 2.8)
    lk.new(tc.outputs["Object"], flow_map2.inputs["Vector"])
    rip2 = noise_node(ns, lk, flow_map2.outputs["Vector"], scale=2.2, detail=4.0, roughness=0.52, loc=(-680, -280))

    # Authentic turbid Midwest muddy-olive-teal Wabash water (deep enough to reflect sky crisply via Fresnel)
    cr = color_ramp(ns, lk, silt.outputs["Fac"], [
        (0.20, srgb(0.11, 0.175, 0.145)),  # deep river olive-teal
        (0.55, srgb(0.155, 0.225, 0.180)), # classic Wabash olive-slate
        (0.85, srgb(0.21, 0.255, 0.195)),  # sunlit silty olive-brown shallow
    ], loc=(-460, 260))
    lk.new(cr.outputs["Color"], bs.inputs["Base Color"])

    r_map = map_range(ns, lk, rip2.outputs["Fac"], 0.2, 0.85, 0.04, 0.09, loc=(-120, 40))
    lk.new(r_map.outputs["Result"], bs.inputs["Roughness"])
    bs.inputs["IOR"].default_value = 1.333
    bs.inputs["Specular IOR Level"].default_value = 0.58
    bs.inputs["Coat Weight"].default_value = 0.40
    bs.inputs["Coat Roughness"].default_value = 0.03

    h = math_node(ns, lk, "ADD",
                  math_node(ns, lk, "MULTIPLY", rip1.outputs["Fac"], 0.65, loc=(-360, -140)).outputs["Value"],
                  math_node(ns, lk, "MULTIPLY", rip2.outputs["Fac"], 0.35, loc=(-360, -280)).outputs["Value"],
                  loc=(-100, -200))
    bp = bump_node(ns, lk, h.outputs["Value"], strength=0.34, distance=0.030, loc=(200, -240))
    lk.new(bp.outputs["Normal"], bs.inputs["Normal"])

    set_viewport_color(m, srgb(0.15, 0.22, 0.18))
    return m


def build_riprap_riverbank_stone():
    m, ns, lk, bs = new_mat(
        "Mat_Riprap_Riverbank_Stone",
        "Turf, Soil & Water",
        "Angular coarse limestone/dolomite riprap boulders lining the Wabash River banks and bridge abutments.",
        meter_scale=1.0,
        provenance="Procedural campus-meter PBR calibrated to INDOT Wabash River bank limestone riprap armor stone.",
        roughness_range="0.80-0.94",
        tags=("riprap", "riverbank", "stone", "boulder"),
    )
    tc = ns.new("ShaderNodeTexCoord"); tc.location = (-1200, 0)

    # Strong organic rock fracture warp so boulders never read as geometric Voronoi wireframe cells
    warp = noise_node(ns, lk, tc.outputs["Object"], scale=3.2, detail=6.0, roughness=0.72, loc=(-940, -160))
    warped = mix_rgba(ns, lk, "MIX", factor=0.22, a_val=tc.outputs["Object"], b_val=warp.outputs["Color"], loc=(-860, 140))
    vor_f1 = voronoi_node(ns, lk, warped.outputs[2], scale=2.7, feature="F1", randomness=0.96, loc=(-620, 260))
    vor_edge = voronoi_node(ns, lk, warped.outputs[2], scale=2.7, feature="DISTANCE_TO_EDGE", randomness=0.96, loc=(-620, -20))
    rock_facets = noise_node(ns, lk, tc.outputs["Object"], scale=7.5, detail=8.0, roughness=0.76, distortion=0.30, loc=(-620, -260))
    rock_detail = noise_node(ns, lk, tc.outputs["Object"], scale=26.0, detail=7.0, roughness=0.80, loc=(-620, -480))

    # Soft realistic shadow crevices between overlapping fractured boulders
    edge_mask = map_range(ns, lk, vor_edge.outputs["Distance"], 0.008, 0.14, 0.0, 1.0, loc=(-320, -20))

    # Weathered Indiana quarry limestone/dolomite angular boulder colors with internal facet shading
    rock_cr = color_ramp(ns, lk, vor_f1.outputs["Color"], [
        (0.05, srgb(0.36, 0.355, 0.335)),  # dark damp gray dolomite
        (0.35, srgb(0.49, 0.475, 0.440)),  # weathered gray-buff
        (0.68, srgb(0.59, 0.565, 0.515)),  # quarry limestone tan-gray
        (0.92, srgb(0.68, 0.645, 0.580)),  # bleached light limestone face
    ], loc=(-320, 260))
    facet_shade = map_range(ns, lk, rock_facets.outputs["Fac"], 0.22, 0.80, 0.76, 1.16, loc=(-320, -260))
    rock_mod = mix_rgba(ns, lk, "MULTIPLY", factor=0.88, a_val=rock_cr.outputs["Color"], b_val=facet_shade.outputs["Result"], loc=(-80, 240))

    # Natural shaded stone crevice (not artificial pure black!)
    col = mix_rgba(ns, lk, "MIX", factor=edge_mask.outputs["Result"], a_val=srgb(0.19, 0.185, 0.172), b_val=rock_mod.outputs[2], loc=(120, 200))
    lk.new(col.outputs[2], bs.inputs["Base Color"])

    r_map = map_range(ns, lk, rock_detail.outputs["Fac"], 0.2, 0.85, 0.82, 0.95, loc=(40, -60))
    lk.new(r_map.outputs["Result"], bs.inputs["Roughness"])
    bs.inputs["Specular IOR Level"].default_value = 0.26

    h_rock = math_node(ns, lk, "ADD",
                       math_node(ns, lk, "MULTIPLY", rock_facets.outputs["Fac"], 0.60, loc=(-140, -320)).outputs["Value"],
                       math_node(ns, lk, "MULTIPLY", rock_detail.outputs["Fac"], 0.40, loc=(-140, -440)).outputs["Value"],
                       loc=(20, -340))
    h = math_node(ns, lk, "MULTIPLY", edge_mask.outputs["Result"], h_rock.outputs["Value"], loc=(160, -280))
    bp = bump_node(ns, lk, h.outputs["Value"], strength=0.84, distance=0.045, loc=(300, -280))
    lk.new(bp.outputs["Normal"], bs.inputs["Normal"])

    set_viewport_color(m, srgb(0.52, 0.50, 0.46))
    return m


# ---------------------------------------------------------------------------
# CATEGORY 4: METALS & FIXTURE FINISHES
# ---------------------------------------------------------------------------

def build_metal_purdue_black_cast_iron():
    m, ns, lk, bs = new_mat(
        "Mat_Metal_PurdueBlack_CastIron",
        "Metals & Fixture Finishes",
        "Historic Purdue black satin powder-coated cast iron for fluted acorn lampposts, bollards, benches, and trash stations.",
        meter_scale=1.0,
        provenance="Procedural campus-meter PBR calibrated to Purdue campus exterior black cast-iron street furniture.",
        roughness_range="0.34-0.44",
        tags=("metal", "cast_iron", "purdue_black", "lamppost"),
    )
    tc = ns.new("ShaderNodeTexCoord"); tc.location = (-980, 0)
    macro = noise_node(ns, lk, tc.outputs["Object"], scale=2.5, detail=4.0, roughness=0.60, loc=(-700, 200))
    grain = noise_node(ns, lk, tc.outputs["Object"], scale=165.0, detail=6.0, roughness=0.75, loc=(-700, -100))

    cr = color_ramp(ns, lk, macro.outputs["Fac"], [
        (0.20, srgb(0.085, 0.090, 0.098)),
        (0.80, srgb(0.135, 0.142, 0.152)),
    ], loc=(-360, 200))
    lk.new(cr.outputs["Color"], bs.inputs["Base Color"])

    bs.inputs["Metallic"].default_value = 0.86
    r_map = map_range(ns, lk, macro.outputs["Fac"], 0.2, 0.85, 0.34, 0.44, loc=(-60, -40))
    lk.new(r_map.outputs["Result"], bs.inputs["Roughness"])
    bs.inputs["Coat Weight"].default_value = 0.14
    bs.inputs["Coat Roughness"].default_value = 0.28

    bp = bump_node(ns, lk, grain.outputs["Fac"], strength=0.20, distance=0.0009, loc=(200, -240))
    lk.new(bp.outputs["Normal"], bs.inputs["Normal"])

    set_viewport_color(m, srgb(0.11, 0.115, 0.125))
    return m


def build_metal_galvanized_pole():
    m, ns, lk, bs = new_mat(
        "Mat_Metal_Galvanized_Pole",
        "Metals & Fixture Finishes",
        "Hot-dip galvanized zinc-coated steel for traffic signal poles, sign posts, and street light mast arms with crystalline zinc spangle.",
        meter_scale=1.0,
        provenance="Procedural campus-meter PBR calibrated to hot-dip galvanized municipal traffic & sign poles.",
        roughness_range="0.26-0.46",
        tags=("metal", "galvanized", "steel", "pole"),
    )
    tc = ns.new("ShaderNodeTexCoord"); tc.location = (-1000, 0)
    spangle = voronoi_node(ns, lk, tc.outputs["Object"], scale=48.0, feature="F1", randomness=0.92, loc=(-720, 180))
    oxide = noise_node(ns, lk, tc.outputs["Object"], scale=3.0, detail=5.0, roughness=0.65, loc=(-720, -120))

    sp_cr = color_ramp(ns, lk, spangle.outputs["Color"], [
        (0.05, srgb(0.54, 0.565, 0.59)),
        (0.50, srgb(0.67, 0.695, 0.72)),
        (0.92, srgb(0.79, 0.81, 0.83)),
    ], loc=(-400, 200))
    ox_mod = map_range(ns, lk, oxide.outputs["Fac"], 0.2, 0.85, 0.88, 1.06, loc=(-400, -80))
    col = mix_rgba(ns, lk, "MULTIPLY", factor=0.75, a_val=sp_cr.outputs["Color"], b_val=ox_mod.outputs["Result"], loc=(-60, 160))
    lk.new(col.outputs[2], bs.inputs["Base Color"])

    bs.inputs["Metallic"].default_value = 0.92
    r_map = map_range(ns, lk, spangle.outputs["Color"], 0.0, 1.0, 0.26, 0.46, loc=(-40, -120))
    lk.new(r_map.outputs["Result"], bs.inputs["Roughness"])

    bp = bump_node(ns, lk, oxide.outputs["Fac"], strength=0.12, distance=0.0006, loc=(220, -240))
    lk.new(bp.outputs["Normal"], bs.inputs["Normal"])

    set_viewport_color(m, srgb(0.68, 0.70, 0.73))
    return m


def build_metal_weathering_steel():
    m, ns, lk, bs = new_mat(
        "Mat_Metal_Weathering_Steel",
        "Metals & Fixture Finishes",
        "Architectural Corten weathering steel with rich oxidized burnt-orange/sienna rust patina and dark iron-oxide mottling for modern planters & bioswale weirs.",
        meter_scale=1.0,
        provenance="Procedural campus-meter PBR calibrated to architectural Corten A588 weathering steel.",
        roughness_range="0.66-0.88",
        tags=("metal", "corten", "weathering_steel", "rust"),
    )
    tc = ns.new("ShaderNodeTexCoord"); tc.location = (-1040, 0)
    # Slight vertical streak stretch for authentic rain-washed rust patina
    mp = ns.new("ShaderNodeMapping"); mp.location = (-840, 200)
    mp.inputs["Scale"].default_value = (1.6, 1.6, 0.65)
    lk.new(tc.outputs["Object"], mp.inputs["Vector"])

    patina = noise_node(ns, lk, mp.outputs["Vector"], scale=1.8, detail=7.0, roughness=0.74, distortion=0.35, loc=(-620, 200))
    oxide_grain = noise_node(ns, lk, tc.outputs["Object"], scale=68.0, detail=6.0, roughness=0.80, loc=(-620, -120))

    cr = color_ramp(ns, lk, patina.outputs["Fac"], [
        (0.18, srgb(0.26, 0.145, 0.095)),  # dark oxidized chocolate-iron
        (0.45, srgb(0.47, 0.225, 0.115)),  # deep burnt rust sienna
        (0.72, srgb(0.62, 0.305, 0.135)),  # warm Corten oxide orange-brown
        (0.90, srgb(0.70, 0.375, 0.165)),  # bright fresh rust highlight
    ], loc=(-300, 220))
    lk.new(cr.outputs["Color"], bs.inputs["Base Color"])

    # Less oxidized darker zones retain moderate metallic glint; heavy rust is matte mineral
    met_map = map_range(ns, lk, patina.outputs["Fac"], 0.18, 0.72, 0.55, 0.10, loc=(-160, 0))
    lk.new(met_map.outputs["Result"], bs.inputs["Metallic"])

    r_map = map_range(ns, lk, patina.outputs["Fac"], 0.18, 0.80, 0.66, 0.88, loc=(-160, -180))
    lk.new(r_map.outputs["Result"], bs.inputs["Roughness"])

    h = math_node(ns, lk, "ADD",
                  math_node(ns, lk, "MULTIPLY", patina.outputs["Fac"], 0.55, loc=(-240, -320)).outputs["Value"],
                  math_node(ns, lk, "MULTIPLY", oxide_grain.outputs["Fac"], 0.45, loc=(-240, -440)).outputs["Value"],
                  loc=(0, -340))
    bp = bump_node(ns, lk, h.outputs["Value"], strength=0.35, distance=0.0025, loc=(220, -300))
    lk.new(bp.outputs["Normal"], bs.inputs["Normal"])

    set_viewport_color(m, srgb(0.55, 0.27, 0.13))
    return m


def build_metal_bronze_plaque():
    m, ns, lk, bs = new_mat(
        "Mat_Metal_Bronze_Plaque",
        "Metals & Fixture Finishes",
        "Architectural statuary and commemorative Purdue plaque bronze with deep antique brown-bronze patina and warm golden-bronze burnished variation.",
        meter_scale=1.0,
        provenance="Procedural campus-meter PBR calibrated to Purdue campus commemorative plaques & statuary bronze.",
        roughness_range="0.26-0.42",
        tags=("metal", "bronze", "plaque", "statuary"),
    )
    tc = ns.new("ShaderNodeTexCoord"); tc.location = (-980, 0)
    patina = noise_node(ns, lk, tc.outputs["Object"], scale=4.5, detail=5.0, roughness=0.65, loc=(-700, 200))
    micro = noise_node(ns, lk, tc.outputs["Object"], scale=95.0, detail=5.0, roughness=0.72, loc=(-700, -100))

    cr = color_ramp(ns, lk, patina.outputs["Fac"], [
        (0.20, srgb(0.27, 0.205, 0.132)),  # deep statuary antique bronze
        (0.55, srgb(0.44, 0.335, 0.205)),  # classic rubbed campus bronze
        (0.86, srgb(0.62, 0.485, 0.295)),  # warm burnished Boilermaker bronze highlight
    ], loc=(-360, 200))
    lk.new(cr.outputs["Color"], bs.inputs["Base Color"])

    bs.inputs["Metallic"].default_value = 0.93
    r_map = map_range(ns, lk, patina.outputs["Fac"], 0.2, 0.85, 0.42, 0.26, loc=(-60, -40))
    lk.new(r_map.outputs["Result"], bs.inputs["Roughness"])

    bp = bump_node(ns, lk, micro.outputs["Fac"], strength=0.14, distance=0.0008, loc=(200, -240))
    lk.new(bp.outputs["Normal"], bs.inputs["Normal"])

    set_viewport_color(m, srgb(0.45, 0.34, 0.21))
    return m


def build_wood_teak_bench_slat():
    m, ns, lk, bs = new_mat(
        "Mat_Wood_Teak_BenchSlat",
        "Metals & Fixture Finishes",
        "Architectural exterior oiled teak bench slats for WALC/Loeb plaza seating with linear wood grain, pore relief, and satin-matte outdoor finish.",
        meter_scale=1.0,
        provenance="Procedural campus-meter PBR calibrated to exterior oiled architectural teak campus benches.",
        roughness_range="0.56-0.74",
        tags=("wood", "teak", "bench", "slat"),
    )
    tc = ns.new("ShaderNodeTexCoord"); tc.location = (-1140, 0)
    mp = ns.new("ShaderNodeMapping"); mp.location = (-920, 200)
    mp.inputs["Scale"].default_value = (1.4, 15.0, 15.0)
    lk.new(tc.outputs["Object"], mp.inputs["Vector"])

    # Wood grain rings + linear vessel fibers
    wave = ns.new("ShaderNodeTexWave"); wave.location = (-680, 240)
    wave.wave_type = "RINGS"
    wave.rings_direction = "X"
    wave.inputs["Scale"].default_value = 2.4
    wave.inputs["Distortion"].default_value = 5.5
    wave.inputs["Detail"].default_value = 5.0
    wave.inputs["Detail Scale"].default_value = 1.6
    lk.new(mp.outputs["Vector"], wave.inputs["Vector"])

    pores = noise_node(ns, lk, mp.outputs["Vector"], scale=18.0, detail=6.0, roughness=0.75, loc=(-680, -100))

    cr = color_ramp(ns, lk, wave.outputs["Fac"], [
        (0.15, srgb(0.36, 0.22, 0.12)),   # dark teak grain line
        (0.48, srgb(0.52, 0.335, 0.195)), # rich oiled honey-amber teak
        (0.78, srgb(0.62, 0.425, 0.255)), # warm sunlit teak heartwood
        (0.94, srgb(0.54, 0.385, 0.245)), # slight outdoor weathered warmth
    ], loc=(-360, 220))
    pore_mod = map_range(ns, lk, pores.outputs["Fac"], 0.2, 0.85, 0.88, 1.06, loc=(-360, -60))
    col = mix_rgba(ns, lk, "MULTIPLY", factor=0.70, a_val=cr.outputs["Color"], b_val=pore_mod.outputs["Result"], loc=(-40, 180))
    lk.new(col.outputs[2], bs.inputs["Base Color"])

    r_map = map_range(ns, lk, wave.outputs["Fac"], 0.15, 0.85, 0.72, 0.56, loc=(-20, -80))
    lk.new(r_map.outputs["Result"], bs.inputs["Roughness"])
    bs.inputs["Specular IOR Level"].default_value = 0.38

    h = math_node(ns, lk, "ADD",
                  math_node(ns, lk, "MULTIPLY", wave.outputs["Fac"], 0.45, loc=(-260, -260)).outputs["Value"],
                  math_node(ns, lk, "MULTIPLY", pores.outputs["Fac"], 0.55, loc=(-260, -380)).outputs["Value"],
                  loc=(0, -300))
    bp = bump_node(ns, lk, h.outputs["Value"], strength=0.26, distance=0.0018, loc=(220, -280))
    lk.new(bp.outputs["Normal"], bs.inputs["Normal"])

    set_viewport_color(m, srgb(0.52, 0.34, 0.20))
    return m


def build_glass_bus_shelter():
    m, ns, lk, bs = new_mat(
        "Mat_Glass_BusShelter",
        "Metals & Fixture Finishes",
        "Tempered architectural safety glazing for West Lafayette CityBus transit shelters with subtle low-iron green-blue tint and realistic Fresnel reflection.",
        meter_scale=1.0,
        provenance="Procedural campus-meter PBR calibrated to 10 mm tempered architectural transit shelter glazing.",
        roughness_range="0.04-0.06",
        tags=("glass", "glazing", "bus_shelter", "transit"),
    )
    m.surface_render_method = "DITHERED"
    m.use_raytrace_refraction = True

    tc = ns.new("ShaderNodeTexCoord"); tc.location = (-900, 0)
    micro = noise_node(ns, lk, tc.outputs["Object"], scale=3.5, detail=2.0, roughness=0.5, loc=(-640, -100))

    bs.inputs["Base Color"].default_value = srgb(0.84, 0.935, 0.920)
    bs.inputs["Transmission Weight"].default_value = 0.90
    bs.inputs["IOR"].default_value = 1.52
    r_map = map_range(ns, lk, micro.outputs["Fac"], 0.2, 0.8, 0.04, 0.065, loc=(-260, -100))
    lk.new(r_map.outputs["Result"], bs.inputs["Roughness"])
    bs.inputs["Coat Weight"].default_value = 0.22
    bs.inputs["Coat Roughness"].default_value = 0.025
    bs.inputs["Alpha"].default_value = 1.0

    set_viewport_color(m, srgb(0.75, 0.88, 0.87, 0.38))
    return m


# ---------------------------------------------------------------------------
# Assemble complete library + clean metric viewport swatch board
# ---------------------------------------------------------------------------

def build_all_materials():
    mats = []

    # 1. Roadway & Markings (11 core + 3 bonus Third St branding decals = 14)
    mats.append(build_asphalt_road_fresh())
    mats.append(build_asphalt_road_weathered())
    mats.append(build_asphalt_cycletrack_smooth())
    mats.append(build_thermoplastic_paint(
        "Mat_Paint_White_Thermoplastic",
        "High-contrast reflective highway white thermoplastic lane stripe with fine glass-bead grit and realistic traffic wear.",
        srgb(0.79, 0.785, 0.765), srgb(0.86, 0.855, 0.838), srgb(0.91, 0.905, 0.89),
        0.58, 0.72, 0.24, 0.0022, tags=("white", "thermoplastic"),
    ))
    mats.append(build_thermoplastic_paint(
        "Mat_Paint_Yellow_DoubleLine",
        "MUTCD highway yellow thermoplastic double centerline paint with fine anti-slip aggregate and subtle scuffing.",
        srgb(0.78, 0.56, 0.075), srgb(0.86, 0.65, 0.11), srgb(0.92, 0.73, 0.16),
        0.58, 0.72, 0.24, 0.0022, tags=("yellow", "centerline", "thermoplastic"),
    ))
    mats.append(build_thermoplastic_paint(
        "Mat_Paint_BikeLane_Green",
        "FHWA/MUTCD high-friction green bike-lane acrylic pavement coating for Mitch Daniels Blvd & Stadium Ave protected cycle tracks.",
        srgb(0.11, 0.38, 0.21), srgb(0.15, 0.47, 0.27), srgb(0.20, 0.54, 0.32),
        0.68, 0.82, 0.32, 0.0030, tags=("green", "bike_lane", "acrylic"),
    ))
    mats.append(build_thermoplastic_paint(
        "Mat_Paint_Crosswalk_White",
        "Heavy-duty high-build white crosswalk bar thermoplastic with realistic pedestrian/tire wear mottling.",
        srgb(0.73, 0.725, 0.705), srgb(0.82, 0.815, 0.798), srgb(0.88, 0.878, 0.865),
        0.62, 0.78, 0.28, 0.0025, tags=("crosswalk", "white", "thermoplastic"),
    ))
    mats.append(build_thermoplastic_paint(
        "Mat_Paint_Parking_ADA_Blue",
        "MUTCD accessible parking stall blue acrylic/thermoplastic coating with fine anti-slip grit.",
        srgb(0.08, 0.29, 0.52), srgb(0.11, 0.36, 0.63), srgb(0.15, 0.43, 0.71),
        0.64, 0.78, 0.26, 0.0024, tags=("parking", "ada", "blue"),
    ))
    mats.append(build_thirdst_decal(
        "Mat_ThirdSt_MotionP",
        "thirdst_motion_p.png",
        "Third Street Promenade Purdue Motion 'P' pavement branding decal (2K packed RGBA, official Boilermaker Gold/Black/White).",
        meter_scale=2.5, tags=("motion_p",),
    ))
    mats.append(build_thermoplastic_paint(
        "Mat_ThirdSt_GoldStripe",
        "Third Street Promenade Purdue Boilermaker Gold (#CFB991 / #D8B65C) high-durability acrylic cycle-track accent stripe.",
        hex_col("#B9A072"), hex_col("#CFB991"), hex_col("#DEC68E"),
        0.60, 0.74, 0.24, 0.0020, tags=("third_street", "gold", "purdue_branding"),
    ))
    mats.append(build_thermoplastic_paint(
        "Mat_ThirdSt_BlackAccent",
        "Third Street Promenade deep Boilermaker Black (#18191B) matte-satin anti-slip acrylic cycle-track accent coating.",
        srgb(0.085, 0.088, 0.095), srgb(0.11, 0.114, 0.122), srgb(0.145, 0.150, 0.160),
        0.62, 0.75, 0.24, 0.0020, tags=("third_street", "black", "purdue_branding"),
    ))
    # Bonus Third Street Promenade graphics referenced in README 3.1 & street_view_pavement_audit.md
    mats.append(build_thirdst_decal(
        "Mat_ThirdSt_BoilermakerSpecial",
        "thirdst_boilermaker_special.png",
        "Third Street Promenade Boilermaker Special locomotive medallion pavement decal (2K packed RGBA).",
        meter_scale=3.0, tags=("boilermaker_special",),
    ))
    mats.append(build_thirdst_decal(
        "Mat_ThirdSt_BellTower",
        "thirdst_bell_tower.png",
        "Third Street Promenade Purdue Bell Tower medallion pavement decal (2K packed RGBA).",
        meter_scale=3.0, tags=("bell_tower",),
    ))
    mats.append(build_thirdst_decal(
        "Mat_ThirdSt_GiantLeapsText",
        "thirdst_giant_leaps_text.png",
        "Third Street Promenade 'Every Giant Leap Starts with One Small Step' typographic pavement decal (2K packed RGBA).",
        meter_scale=4.0, tags=("giant_leaps", "typography"),
    ))

    # 2. Concrete & Masonry Hardscape (10)
    mats.append(build_concrete_sidewalk_sawcut_5ft())
    mats.append(build_concrete_curb_weathered())
    mats.append(build_concrete_plaza_exposed_agg())
    mats.append(build_concrete_bridge_deck())
    mats.append(build_purdue_brick_paver(
        "Mat_Brick_Purdue_Herringbone", "purdue_brick_herringbone", 1.624,
        "Purdue signature red clay plaza pavers in true interlocking 90-degree herringbone bond (203x101.5 mm pavers, 1.624 m tile).",
        tags=("herringbone",),
    ))
    mats.append(build_purdue_brick_paver(
        "Mat_Brick_Purdue_FlemishBond", "purdue_brick_flemish", 1.827,
        "Purdue signature red clay pavers in true Flemish bond (alternating stretchers & headers with kiln-flashed accents, 1.827 m tile, Bell Tower & WALC).",
        tags=("flemish_bond",),
        rot_z_deg=90.0,
    ))
    mats.append(build_purdue_brick_paver(
        "Mat_Brick_Purdue_SoldierBorder", "purdue_brick_soldier", 1.624,
        "Purdue dark-red clay soldier-course edge border pavers (aligned upright 101.5x203 mm bricks, 1.624 m tile).",
        tags=("soldier_border",),
        rot_z_deg=90.0,
    ))
    mats.append(build_limestone_bedford_dressed())
    mats.append(build_limestone_bedford_splitface())
    mats.append(build_granite_plaza_dark())

    # 3. Turf, Soil & Water (7)
    mats.append(build_turf_midwest_lush())
    mats.append(build_turf_athletic_striped())
    mats.append(build_mulch_hardwood_dark())
    mats.append(build_soil_bioswale_damp())
    mats.append(build_gravel_riverstone_bioswale())
    mats.append(build_water_wabash_river())
    mats.append(build_riprap_riverbank_stone())

    # 4. Metals & Fixture Finishes (6)
    mats.append(build_metal_purdue_black_cast_iron())
    mats.append(build_metal_galvanized_pole())
    mats.append(build_metal_weathering_steel())
    mats.append(build_metal_bronze_plaque())
    mats.append(build_wood_teak_bench_slat())
    mats.append(build_glass_bus_shelter())

    return mats


def create_viewport_swatch_board(mats):
    """
    Create a clean metric viewport swatch board inside Campus_Materials_SwatchBoard
    so opening campus_materials_library.blend directly displays every material on
    both a flat 2.0 m x 2.0 m metric ground tile and a 0.56 m curved sphere.
    """
    col = bpy.data.collections.new("Campus_Materials_SwatchBoard")
    bpy.context.scene.collection.children.link(col)

    cols_per_row = 7
    pitch_x = 2.65
    pitch_y = 2.95

    asphalt_ref = bpy.data.materials.get("Mat_Asphalt_CycleTrack_Smooth")

    for idx, mat in enumerate(mats):
        r = idx // cols_per_row
        c = idx % cols_per_row
        cx = (c - (cols_per_row - 1) / 2.0) * pitch_x
        cy = -r * pitch_y

        # Flat 2.0 m x 2.0 m metric tile (sits cleanly at Z=0..0.06 m, vertices in world meters)
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1.0)
        bmesh.ops.scale(bm, vec=(2.0, 2.0, 0.06), verts=bm.verts)
        bmesh.ops.translate(bm, vec=(cx, cy, 0.03), verts=bm.verts)
        # Ensure clean UV map [0,1]x[0,1] on top face for UV decals
        uv_layer = bm.loops.layers.uv.new("UVMap")
        for f in bm.faces:
            for lp in f.loops:
                u = (lp.vert.co.x - (cx - 1.0)) / 2.0
                v = (lp.vert.co.y - (cy - 1.0)) / 2.0
                lp[uv_layer].uv = (u, v)
        mesh = bpy.data.meshes.new(f"SwatchTile_{mat.name}")
        bm.to_mesh(mesh)
        bm.free()
        mesh.materials.append(mat)
        tile_obj = bpy.data.objects.new(f"SwatchTile_{mat.name}", mesh)
        col.objects.link(tile_obj)

        # If this is an alpha-cutout decal, place an underlying smooth asphalt tile at Z=0.025
        # and raise the decal card slightly to Z=0.062 so decals read cleanly over cycle-track asphalt!
        is_decal = mat.name in {
            "Mat_ThirdSt_MotionP", "Mat_ThirdSt_BoilermakerSpecial",
            "Mat_ThirdSt_BellTower", "Mat_ThirdSt_GiantLeapsText",
        }
        if is_decal and asphalt_ref is not None:
            # Make tile_obj a thin crisp decal plane at Z=0.065 and add asphalt base slab below
            bm_d = bmesh.new()
            bmesh.ops.create_grid(bm_d, x_segments=1, y_segments=1, size=0.95)
            # Aspect 2:1 for Giant Leaps banner
            if mat.name == "Mat_ThirdSt_GiantLeapsText":
                bmesh.ops.scale(bm_d, vec=(1.0, 0.5, 1.0), verts=bm_d.verts)
            bmesh.ops.translate(bm_d, vec=(cx, cy, 0.066), verts=bm_d.verts)
            uv_d = bm_d.loops.layers.uv.new("UVMap")
            w_half = 0.95
            h_half = 0.475 if mat.name == "Mat_ThirdSt_GiantLeapsText" else 0.95
            for f in bm_d.faces:
                for lp in f.loops:
                    u = (lp.vert.co.x - (cx - w_half)) / (2.0 * w_half)
                    v = (lp.vert.co.y - (cy - h_half)) / (2.0 * h_half)
                    lp[uv_d].uv = (u, v)
            bm_d.to_mesh(mesh)
            bm_d.free()

            bm_b = bmesh.new()
            bmesh.ops.create_cube(bm_b, size=1.0)
            bmesh.ops.scale(bm_b, vec=(2.0, 2.0, 0.06), verts=bm_b.verts)
            bmesh.ops.translate(bm_b, vec=(cx, cy, 0.03), verts=bm_b.verts)
            m_base = bpy.data.meshes.new(f"SwatchBase_{mat.name}")
            bm_b.to_mesh(m_base)
            bm_b.free()
            m_base.materials.append(asphalt_ref)
            base_obj = bpy.data.objects.new(f"SwatchBase_{mat.name}", m_base)
            col.objects.link(base_obj)
            continue

        # Curved 0.54 m diameter shader sphere resting cleanly on back-right corner of tile
        bm_s = bmesh.new()
        bmesh.ops.create_uvsphere(bm_s, u_segments=32, v_segments=16, radius=0.27)
        bmesh.ops.translate(bm_s, vec=(cx + 0.58, cy + 0.54, 0.33), verts=bm_s.verts)
        for f in bm_s.faces:
            f.smooth = True
        m_sph = bpy.data.meshes.new(f"SwatchSphere_{mat.name}")
        bm_s.to_mesh(m_sph)
        bm_s.free()
        m_sph.materials.append(mat)
        sph_obj = bpy.data.objects.new(f"SwatchSphere_{mat.name}", m_sph)
        col.objects.link(sph_obj)


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.unit_settings.system = "METRIC"
    scene.unit_settings.scale_length = 1.0

    mats = build_all_materials()
    create_viewport_swatch_board(mats)

    # Pack all external images and assert zero unpacked files
    bpy.ops.file.pack_all()
    unpacked = [im.name for im in bpy.data.images if im.source == "FILE" and im.packed_file is None]
    if unpacked:
        raise RuntimeError(f"Unpacked images remain: {unpacked}")

    OUT_BLEND.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT_BLEND), compress=True)
    print(f"SAVED_LIBRARY: {OUT_BLEND}")
    print(f"MATERIAL_COUNT: {len(mats)}")
    print(f"PACKED_IMAGES: {len([im for im in bpy.data.images if im.packed_file is not None])}")


if __name__ == "__main__":
    main()
