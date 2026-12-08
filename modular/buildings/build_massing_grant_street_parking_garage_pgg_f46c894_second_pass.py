"""
Second-pass complete Exterior + Walkable/Driveable Multi-Level Interior builder for:
  Rank 89: Grant Street Parking Garage (PGG, 120 N. Grant St, West Lafayette, IN)
  Building ID: `massing_grant_street_parking_garage_pgg_f46c894`

Exact campus world coordinates (identity transform, meters) matching Purdue GIS OBJECTID 216
(`X in [296.36, 371.75]`, `Y in [-292.76, -190.73]`), Scene
`Building_massing_grant_street_parking_garage_pgg_f46c894`, Export Collection
`Asset_massing_grant_street_parking_garage_pgg_f46c894`, and Root Empty
`AssetRoot_massing_grant_street_parking_garage_pgg_f46c894` at `(0, 0, 0)`.

Run via:
  "/mnt/c/Program Files/Blender Foundation/Blender 5.3/blender.exe" \
    --background --threads 2 \
    --python modular/buildings/build_massing_grant_street_parking_garage_pgg_f46c894_second_pass.py < /dev/null
"""
import math
import os
import numpy as np
import bpy
import bmesh
from mathutils import Vector

# ---------------------------------------------------------------------------
# 1. CONSTANTS & EXACT VERIFIED GIS OID 216 / STREET VIEW / AERIAL METRICS
# ---------------------------------------------------------------------------
BID = "massing_grant_street_parking_garage_pgg_f46c894"
OUT_BLEND = os.path.abspath(f"modular/buildings/{BID}.blend")
SCENE_NAME = f"Building_{BID}"
COLL_NAME = f"Asset_{BID}"
ROOT_NAME = f"AssetRoot_{BID}"

# Main 5-level garage core rectangle (exact campus world space matching GIS OID 216!)
X0, X1 = 300.00, 369.50   # 69.50 m E-W
Y0, Y1 = -289.20, -193.70 # 95.50 m N-S
CX, CY = 0.5 * (X0 + X1), 0.5 * (Y0 + Y1)

# Verified 5-level elevation schedule (L1 ground + 3 coffered spandrel tiers + L5 open-air roof!)
LEVEL_Z = [0.00, 3.60, 6.75, 9.90, 13.05]  # L1..L5 top-of-slab elevations
SLAB_T = 0.28
ROOF_Z = LEVEL_Z[4]       # 13.05 m open-air L5 parking deck
PARAPET_TOP = 14.55       # Top of shallow brick arch parapet & limestone coping
PIER_TOP = 15.25          # Top of brick pier cap above parapet
TOWER_W_H = 19.20         # Monumental SW & NW chamfered glazed elevator/stair towers
TOWER_SE_H = 18.40        # SE chamfered glazed stair tower
TOWER_NE_H = 16.20        # NE solid stepped brick corner bastion

# Two staggered central ramp wells matching esri_z19_aerial_pgg.jpg!
# West-center ramp: x in [325.0, 333.6], y in [-248.0, -220.0] (rises South -> North)
# East-center ramp: x in [335.9, 344.5], y in [-263.0, -235.0] (rises North -> South)
RAMP_W = (325.0, 333.6, -248.0, -220.0)
RAMP_E = (335.9, 344.5, -263.0, -235.0)

MATS = {}


# ---------------------------------------------------------------------------
# 2. SELF-CONTAINED NUMPY ANTI-ALIASED PACKED SIGNAGE & GRAPHIC GENERATOR
# ---------------------------------------------------------------------------
class Canvas:
    STROKES = {
        'A': [((0.08,1.0),(0.50,0.0)), ((0.50,0.0),(0.92,1.0)), ((0.22,0.68),(0.78,0.68))],
        'B': [((0.12,0.0),(0.12,1.0)), ((0.12,0.0),(0.68,0.0)), ((0.68,0.0),(0.86,0.16)), ((0.86,0.16),(0.86,0.34)),
              ((0.86,0.34),(0.68,0.48)), ((0.12,0.48),(0.72,0.48)), ((0.72,0.48),(0.90,0.64)), ((0.90,0.64),(0.90,0.84)),
              ((0.90,0.84),(0.70,1.0)), ((0.12,1.0),(0.70,1.0))],
        'C': [((0.88,0.18),(0.68,0.0)), ((0.68,0.0),(0.32,0.0)), ((0.32,0.0),(0.12,0.22)), ((0.12,0.22),(0.12,0.78)),
              ((0.12,0.78),(0.32,1.0)), ((0.32,1.0),(0.68,1.0)), ((0.68,1.0),(0.88,0.82))],
        'D': [((0.12,0.0),(0.12,1.0)), ((0.12,0.0),(0.62,0.0)), ((0.62,0.0),(0.88,0.24)), ((0.88,0.24),(0.88,0.76)),
              ((0.88,0.76),(0.62,1.0)), ((0.12,1.0),(0.62,1.0))],
        'E': [((0.14,0.0),(0.14,1.0)), ((0.14,0.0),(0.88,0.0)), ((0.14,0.48),(0.74,0.48)), ((0.14,1.0),(0.88,1.0))],
        'F': [((0.14,0.0),(0.14,1.0)), ((0.14,0.0),(0.88,0.0)), ((0.14,0.48),(0.74,0.48))],
        'G': [((0.88,0.18),(0.68,0.0)), ((0.68,0.0),(0.32,0.0)), ((0.32,0.0),(0.12,0.22)), ((0.12,0.22),(0.12,0.78)),
              ((0.12,0.78),(0.32,1.0)), ((0.32,1.0),(0.70,1.0)), ((0.70,1.0),(0.88,0.80)), ((0.88,0.80),(0.88,0.54)), ((0.52,0.54),(0.88,0.54))],
        'H': [((0.14,0.0),(0.14,1.0)), ((0.86,0.0),(0.86,1.0)), ((0.14,0.48),(0.86,0.48))],
        'I': [((0.26,0.0),(0.74,0.0)), ((0.50,0.0),(0.50,1.0)), ((0.26,1.0),(0.74,1.0))],
        'J': [((0.26,0.0),(0.82,0.0)), ((0.68,0.0),(0.68,0.78)), ((0.68,0.78),(0.48,1.0)), ((0.48,1.0),(0.24,1.0)), ((0.24,1.0),(0.12,0.82))],
        'K': [((0.14,0.0),(0.14,1.0)), ((0.86,0.0),(0.18,0.52)), ((0.34,0.42),(0.88,1.0))],
        'L': [((0.16,0.0),(0.16,1.0)), ((0.16,1.0),(0.88,1.0))],
        'M': [((0.10,1.0),(0.10,0.0)), ((0.10,0.0),(0.50,0.60)), ((0.50,0.60),(0.90,0.0)), ((0.90,0.0),(0.90,1.0))],
        'N': [((0.14,1.0),(0.14,0.0)), ((0.14,0.0),(0.86,1.0)), ((0.86,1.0),(0.86,0.0))],
        'O': [((0.32,0.0),(0.68,0.0)), ((0.68,0.0),(0.88,0.22)), ((0.88,0.22),(0.88,0.78)), ((0.88,0.78),(0.68,1.0)),
              ((0.68,1.0),(0.32,1.0)), ((0.32,1.0),(0.12,0.78)), ((0.12,0.78),(0.12,0.22)), ((0.12,0.22),(0.32,0.0))],
        'P': [((0.14,0.0),(0.14,1.0)), ((0.14,0.0),(0.68,0.0)), ((0.68,0.0),(0.88,0.16)), ((0.88,0.16),(0.88,0.38)),
              ((0.88,0.38),(0.68,0.54)), ((0.14,0.54),(0.68,0.54))],
        'R': [((0.14,0.0),(0.14,1.0)), ((0.14,0.0),(0.68,0.0)), ((0.68,0.0),(0.88,0.16)), ((0.88,0.16),(0.88,0.36)),
              ((0.88,0.36),(0.68,0.52)), ((0.14,0.52),(0.68,0.52)), ((0.54,0.52),(0.88,1.0))],
        'S': [((0.86,0.16),(0.66,0.0)), ((0.66,0.0),(0.30,0.0)), ((0.30,0.0),(0.12,0.16)), ((0.12,0.16),(0.12,0.34)),
              ((0.12,0.34),(0.30,0.46)), ((0.30,0.46),(0.70,0.54)), ((0.70,0.54),(0.88,0.68)), ((0.88,0.68),(0.88,0.84)),
              ((0.88,0.84),(0.68,1.0)), ((0.68,1.0),(0.30,1.0)), ((0.30,1.0),(0.12,0.84))],
        'T': [((0.08,0.0),(0.92,0.0)), ((0.50,0.0),(0.50,1.0))],
        'U': [((0.14,0.0),(0.14,0.78)), ((0.14,0.78),(0.34,1.0)), ((0.34,1.0),(0.66,1.0)), ((0.66,1.0),(0.86,0.78)), ((0.86,0.78),(0.86,0.0))],
        'V': [((0.10,0.0),(0.50,1.0)), ((0.50,1.0),(0.90,0.0))],
        'W': [((0.06,0.0),(0.26,1.0)), ((0.26,1.0),(0.50,0.36)), ((0.50,0.36),(0.74,1.0)), ((0.74,1.0),(0.94,0.0))],
        'X': [((0.12,0.0),(0.88,1.0)), ((0.88,0.0),(0.12,1.0))],
        'Y': [((0.10,0.0),(0.50,0.50)), ((0.90,0.0),(0.50,0.50)), ((0.50,0.50),(0.50,1.0))],
        'Z': [((0.12,0.0),(0.88,0.0)), ((0.88,0.0),(0.12,1.0)), ((0.12,1.0),(0.88,1.0))],
        '0': [((0.32,0.0),(0.68,0.0)), ((0.68,0.0),(0.88,0.22)), ((0.88,0.22),(0.88,0.78)), ((0.88,0.78),(0.68,1.0)),
              ((0.68,1.0),(0.32,1.0)), ((0.32,1.0),(0.12,0.78)), ((0.12,0.78),(0.12,0.22)), ((0.12,0.22),(0.32,0.0))],
        '1': [((0.26,0.18),(0.54,0.0)), ((0.54,0.0),(0.54,1.0)), ((0.24,1.0),(0.82,1.0))],
        '2': [((0.14,0.20),(0.34,0.0)), ((0.34,0.0),(0.70,0.0)), ((0.70,0.0),(0.86,0.18)), ((0.86,0.18),(0.86,0.36)),
              ((0.86,0.36),(0.14,1.0)), ((0.14,1.0),(0.88,1.0))],
        '3': [((0.14,0.12),(0.34,0.0)), ((0.34,0.0),(0.70,0.0)), ((0.70,0.0),(0.86,0.18)), ((0.86,0.18),(0.86,0.36)),
              ((0.86,0.36),(0.66,0.48)), ((0.42,0.48),(0.66,0.48)), ((0.66,0.48),(0.88,0.62)), ((0.88,0.62),(0.88,0.82)),
              ((0.88,0.82),(0.68,1.0)), ((0.68,1.0),(0.32,1.0)), ((0.32,1.0),(0.14,0.86))],
        '4': [((0.72,1.0),(0.72,0.0)), ((0.72,0.0),(0.10,0.66)), ((0.10,0.66),(0.92,0.66))],
        '5': [((0.84,0.0),(0.16,0.0)), ((0.16,0.0),(0.14,0.46)), ((0.14,0.46),(0.68,0.46)), ((0.68,0.46),(0.88,0.62)),
              ((0.88,0.62),(0.88,0.82)), ((0.88,0.82),(0.68,1.0)), ((0.68,1.0),(0.28,1.0)), ((0.28,1.0),(0.12,0.84))],
        '6': [((0.82,0.12),(0.64,0.0)), ((0.64,0.0),(0.32,0.0)), ((0.32,0.0),(0.12,0.22)), ((0.12,0.22),(0.12,0.78)),
              ((0.12,0.78),(0.32,1.0)), ((0.32,1.0),(0.68,1.0)), ((0.68,1.0),(0.88,0.80)), ((0.88,0.80),(0.88,0.60)),
              ((0.88,0.60),(0.68,0.44)), ((0.68,0.44),(0.14,0.44))],
        '7': [((0.12,0.0),(0.88,0.0)), ((0.88,0.0),(0.36,1.0))],
        '-': [((0.18,0.50),(0.82,0.50))],
        '/': [((0.82,0.0),(0.18,1.0))],
        '\'': [((0.50,0.0),(0.50,0.28))],
        '"': [((0.36,0.0),(0.36,0.28)), ((0.64,0.0),(0.64,0.28))],
        '.': [((0.46,0.90),(0.54,0.90))],
        ' ': [],
    }

    def __init__(self, name, w, h, bg_rgb=(24, 26, 30)):
        self.name = name
        self.w = w
        self.h = h
        self.img = np.empty((h, w, 4), dtype=np.float32)
        self.img[:, :, 0] = bg_rgb[0] / 255.0
        self.img[:, :, 1] = bg_rgb[1] / 255.0
        self.img[:, :, 2] = bg_rgb[2] / 255.0
        self.img[:, :, 3] = 1.0

    def rect(self, x0, y0, x1, y1, rgb):
        xa, xb = max(0, int(x0)), min(self.w, int(x1))
        ya, yb = max(0, int(y0)), min(self.h, int(y1))
        if xb <= xa or yb <= ya:
            return
        self.img[ya:yb, xa:xb, 0] = rgb[0] / 255.0
        self.img[ya:yb, xa:xb, 1] = rgb[1] / 255.0
        self.img[ya:yb, xa:xb, 2] = rgb[2] / 255.0

    def border(self, bw, rgb):
        self.rect(0, 0, self.w, bw, rgb)
        self.rect(0, self.h - bw, self.w, self.h, rgb)
        self.rect(0, 0, bw, self.h, rgb)
        self.rect(self.w - bw, 0, self.w, self.h, rgb)

    def line_aa(self, x0, y0, x1, y1, radius, rgb):
        pad = radius + 2.0
        xa, xb = max(0, int(min(x0, x1) - pad)), min(self.w, int(max(x0, x1) + pad) + 1)
        ya, yb = max(0, int(min(y0, y1) - pad)), min(self.h, int(max(y0, y1) + pad) + 1)
        if xb <= xa or yb <= ya:
            return
        yy, xx = np.mgrid[ya:yb, xa:xb].astype(np.float32)
        dx, dy = float(x1 - x0), float(y1 - y0)
        l2 = dx * dx + dy * dy
        t = 0.0 if l2 < 1e-6 else np.clip(((xx - x0) * dx + (yy - y0) * dy) / l2, 0.0, 1.0)
        dist = np.sqrt((xx - (x0 + t * dx)) ** 2 + (yy - (y0 + t * dy)) ** 2)
        alpha = np.clip(radius + 0.75 - dist, 0.0, 1.0)[:, :, None]
        col = np.array([rgb[0] / 255.0, rgb[1] / 255.0, rgb[2] / 255.0], dtype=np.float32)
        self.img[ya:yb, xa:xb, :3] = self.img[ya:yb, xa:xb, :3] * (1.0 - alpha) + col * alpha

    def text(self, s, x_center, y_top, scale, rgb, align='center'):
        txt = s.upper()
        cw, ch, sp = 4.8 * scale, 6.8 * scale, 1.45 * scale
        tw = len(txt) * (cw + sp) - sp
        x0 = (x_center - 0.5 * tw) if align == 'center' else float(x_center)
        rad = max(1.0, 0.65 * scale)
        for ci, ch_c in enumerate(txt):
            gx = x0 + ci * (cw + sp)
            for (u0, v0), (u1, v1) in self.STROKES.get(ch_c, []):
                self.line_aa(gx + u0 * cw, y_top + v0 * ch, gx + u1 * cw, y_top + v1 * ch, rad, rgb)

    def to_image(self):
        img = bpy.data.images.new(name=self.name, width=self.w, height=self.h, alpha=True)
        img.pixels.foreach_set(self.img[::-1, :, :].ravel())
        img.pack()
        return img


# ---------------------------------------------------------------------------
# 3. PORTABLE NEUTRAL-DAYLIGHT PROCEDURAL PBR MATERIALS & PACKED SIGNAGE
# ---------------------------------------------------------------------------
def build_materials():
    def new_mat(name):
        m = bpy.data.materials.new(name=name)
        m.use_nodes = True
        nt = m.node_tree
        nt.nodes.clear()
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
        nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
        return m, nt, bsdf, out

    def quick_pbr(key, name, color, rough=0.65, metal=0.0, noise_scale=0.0, bump_str=0.0, spec=0.30, coat=0.0):
        m, nt, bsdf, _ = new_mat(name)
        bsdf.inputs["Base Color"].default_value = color
        bsdf.inputs["Roughness"].default_value = rough
        bsdf.inputs["Metallic"].default_value = metal
        if "Specular IOR Level" in bsdf.inputs:
            bsdf.inputs["Specular IOR Level"].default_value = spec
        if coat > 0.0 and "Coat Weight" in bsdf.inputs:
            bsdf.inputs["Coat Weight"].default_value = coat
        if noise_scale > 0.0 and bump_str > 0.0:
            tc = nt.nodes.new("ShaderNodeTexCoord")
            ns = nt.nodes.new("ShaderNodeTexNoise")
            ns.inputs["Scale"].default_value = noise_scale; ns.inputs["Detail"].default_value = 6.0
            nt.links.new(tc.outputs["Object"], ns.inputs["Vector"])
            bmp = nt.nodes.new("ShaderNodeBump")
            bmp.inputs["Strength"].default_value = bump_str; bmp.inputs["Distance"].default_value = 0.012
            nt.links.new(ns.outputs["Fac"], bmp.inputs["Height"])
            nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
        MATS[key] = m

    # 1. TRUE 3D TRIPLANAR PURDUE TAPESTRY BRICK (calibrated neutral daylight + subtle clinker fleck variation!)
    m, nt, bsdf, _ = new_mat("PGG_Brick_Purdue")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep_p = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Object"], sep_p.inputs["Vector"])
    geom = nt.nodes.new("ShaderNodeNewGeometry")
    sep_n = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(geom.outputs["Normal"], sep_n.inputs["Vector"])
    abs_nx = nt.nodes.new("ShaderNodeMath"); abs_nx.operation = 'ABSOLUTE'; nt.links.new(sep_n.outputs["X"], abs_nx.inputs[0])
    w_x = nt.nodes.new("ShaderNodeMapRange"); w_x.inputs["From Min"].default_value = 0.42; w_x.inputs["From Max"].default_value = 0.58
    nt.links.new(abs_nx.outputs["Value"], w_x.inputs["Value"])
    comb_xz = nt.nodes.new("ShaderNodeCombineXYZ"); nt.links.new(sep_p.outputs["X"], comb_xz.inputs["X"]); nt.links.new(sep_p.outputs["Z"], comb_xz.inputs["Y"])
    comb_yz = nt.nodes.new("ShaderNodeCombineXYZ"); nt.links.new(sep_p.outputs["Y"], comb_yz.inputs["X"]); nt.links.new(sep_p.outputs["Z"], comb_yz.inputs["Y"])

    def brick_node():
        bn = nt.nodes.new("ShaderNodeTexBrick")
        bn.offset = 0.5
        bn.inputs["Scale"].default_value = 1.0
        bn.inputs["Brick Width"].default_value = 0.30
        bn.inputs["Row Height"].default_value = 0.105
        bn.inputs["Mortar Size"].default_value = 0.011
        bn.inputs["Mortar Smooth"].default_value = 0.25
        bn.inputs["Bias"].default_value = -0.18
        bn.inputs["Color1"].default_value = (0.105, 0.025, 0.012, 1.0)
        bn.inputs["Color2"].default_value = (0.036, 0.010, 0.006, 1.0)  # rich Purdue tapestry clinker brick flecks!
        bn.inputs["Mortar"].default_value = (0.155, 0.142, 0.125, 1.0)
        return bn

    bxz = brick_node(); nt.links.new(comb_xz.outputs["Vector"], bxz.inputs["Vector"])
    byz = brick_node(); nt.links.new(comb_yz.outputs["Vector"], byz.inputs["Vector"])
    mbc = nt.nodes.new("ShaderNodeMix"); mbc.data_type = 'RGBA'
    nt.links.new(w_x.outputs["Result"], mbc.inputs["Factor"]); nt.links.new(bxz.outputs["Color"], mbc.inputs["A"]); nt.links.new(byz.outputs["Color"], mbc.inputs["B"])
    mbf = nt.nodes.new("ShaderNodeMix"); mbf.data_type = 'FLOAT'
    nt.links.new(w_x.outputs["Result"], mbf.inputs["Factor"]); nt.links.new(bxz.outputs["Fac"], mbf.inputs["A"]); nt.links.new(byz.outputs["Fac"], mbf.inputs["B"])
    ns_m = nt.nodes.new("ShaderNodeTexNoise"); ns_m.inputs["Scale"].default_value = 0.55; ns_m.inputs["Detail"].default_value = 6.0
    nt.links.new(tc.outputs["Object"], ns_m.inputs["Vector"])
    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].position = 0.22; cr.color_ramp.elements[0].color = (0.72, 0.62, 0.52, 1.0)
    cr.color_ramp.elements[1].position = 0.78; cr.color_ramp.elements[1].color = (1.06, 0.98, 0.92, 1.0)
    nt.links.new(ns_m.outputs["Fac"], cr.inputs["Fac"])
    mw = nt.nodes.new("ShaderNodeMix"); mw.data_type = 'RGBA'; mw.blend_type = 'MULTIPLY'; mw.inputs["Factor"].default_value = 0.40
    nt.links.new(mbc.outputs["Result"], mw.inputs["A"]); nt.links.new(cr.outputs["Color"], mw.inputs["B"])
    nt.links.new(mw.outputs["Result"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.91
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.13
    bmp = nt.nodes.new("ShaderNodeBump"); bmp.inputs["Strength"].default_value = 0.45; bmp.inputs["Distance"].default_value = 0.012
    nt.links.new(mbf.outputs["Result"], bmp.inputs["Height"]); nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    MATS["brick"] = m

    # 2. Warm Buff Precast Concrete Spandrels, Indiana Limestone Caps & Broom-Finished Concrete Decks!
    quick_pbr("precast",    "PGG_Precast_Spandrel",  (0.35, 0.31, 0.25, 1.0), 0.84, 0.0, 2.5, 0.14, spec=0.16)
    quick_pbr("precast_in", "PGG_Precast_Coffer",    (0.25, 0.22, 0.17, 1.0), 0.86, 0.0, 3.0, 0.16, spec=0.16)
    quick_pbr("lime",       "PGG_Limestone",         (0.43, 0.39, 0.32, 1.0), 0.80, 0.0, 2.2, 0.16, spec=0.18)
    quick_pbr("deck",       "PGG_Deck_Concrete",     (0.24, 0.24, 0.23, 1.0), 0.86, 0.0, 4.5, 0.18, spec=0.16)
    quick_pbr("deck_ramp",  "PGG_Ramp_Concrete",     (0.21, 0.20, 0.19, 1.0), 0.88, 0.0, 5.5, 0.20, spec=0.15)
    quick_pbr("ceil_conc",  "PGG_Ceil_DoubleTee",    (0.32, 0.31, 0.29, 1.0), 0.88, 0.0, 3.2, 0.12, spec=0.15)
    quick_pbr("col_conc",   "PGG_Col_Concrete",      (0.34, 0.32, 0.29, 1.0), 0.84, 0.0, 3.5, 0.12, spec=0.16)
    quick_pbr("slate_roof", "PGG_Pavilion_Slate",    (0.085, 0.088, 0.095, 1.0), 0.84, 0.0, 9.0, 0.30, spec=0.18)
    quick_pbr("terrazzo",   "PGG_Lobby_Terrazzo",    (0.62, 0.59, 0.53, 1.0), 0.24, 0.0, 24.0, 0.04, spec=0.45)
    quick_pbr("plaster",    "PGG_Lobby_Plaster",     (0.82, 0.80, 0.76, 1.0), 0.86, 0.0, 12.0, 0.03, spec=0.18)
    quick_pbr("frame",      "PGG_Frame_Bronze",      (0.075, 0.065, 0.058, 1.0), 0.38, 0.68)
    quick_pbr("steel_dark", "PGG_Steel_Dark",        (0.08, 0.085, 0.092, 1.0), 0.42, 0.70)
    quick_pbr("stainless",  "PGG_Stainless",         (0.76, 0.78, 0.80, 1.0), 0.22, 0.92)
    quick_pbr("stripe_w",   "PGG_Stripe_White",      (0.84, 0.83, 0.80, 1.0), 0.78, 0.0, 8.0, 0.05, spec=0.16)
    quick_pbr("stripe_ada", "PGG_Stripe_ADA_Blue",   (0.04, 0.24, 0.64, 1.0), 0.76, 0.0, 8.0, 0.05, spec=0.18)
    quick_pbr("safety_yel", "PGG_Safety_Yellow",     (0.82, 0.62, 0.04, 1.0), 0.42, 0.05)
    quick_pbr("safety_red", "PGG_Gate_Red",          (0.68, 0.06, 0.04, 1.0), 0.40, 0.08)
    quick_pbr("gold",       "PGG_Purdue_Gold",       (0.62, 0.46, 0.15, 1.0), 0.34, 0.58)
    quick_pbr("nosing",     "PGG_Stair_Nosing",      (0.06, 0.065, 0.072, 1.0), 0.58, 0.0)
    quick_pbr("mon_green",  "PGG_Monument_Slate",    (0.18, 0.23, 0.20, 1.0), 0.65, 0.12)

    # 3. Smoked Dark-Bronze Architectural Curtain-Wall Glass (transparent shadow rays -> sunlit elevator lobbies & stairwells!)
    m, nt, _, out = new_mat("PGG_Glass_Smoked")
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    tr = nt.nodes.new("ShaderNodeBsdfTransparent"); tr.inputs["Color"].default_value = (0.31, 0.27, 0.22, 1.0)
    gl = nt.nodes.new("ShaderNodeBsdfGlossy"); gl.inputs["Color"].default_value = (0.38, 0.42, 0.46, 1.0); gl.inputs["Roughness"].default_value = 0.035
    fr = nt.nodes.new("ShaderNodeLayerWeight"); fr.inputs["Blend"].default_value = 0.35
    mx = nt.nodes.new("ShaderNodeMixShader"); nt.links.new(fr.outputs["Facing"], mx.inputs["Fac"])
    nt.links.new(tr.outputs["BSDF"], mx.inputs[1]); nt.links.new(gl.outputs["BSDF"], mx.inputs[2])
    lw = nt.nodes.new("ShaderNodeLightPath")
    msh = nt.nodes.new("ShaderNodeMixShader"); nt.links.new(lw.outputs["Is Shadow Ray"], msh.inputs["Fac"])
    nt.links.new(mx.outputs["Shader"], msh.inputs[1]); nt.links.new(tr.outputs["BSDF"], msh.inputs[2])
    nt.links.new(msh.outputs["Shader"], out.inputs["Surface"])
    MATS["glass"] = m

    # 4. Native Emissive Fixtures
    def emit_mat(key, name, color, strength):
        m, nt, _, out = new_mat(name)
        nt.nodes.clear()
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        em = nt.nodes.new("ShaderNodeEmission"); em.inputs["Color"].default_value = color; em.inputs["Strength"].default_value = strength
        nt.links.new(em.outputs["Emission"], out.inputs["Surface"])
        MATS[key] = m

    emit_mat("led_strip", "PGG_Emit_LinearLED", (1.0, 0.97, 0.92, 1.0), 18.0)
    emit_mat("led_warm",  "PGG_Emit_WarmLamp",  (1.0, 0.88, 0.64, 1.0), 16.0)
    emit_mat("exit_grn",  "PGG_Emit_ExitSign",  (0.06, 0.88, 0.26, 1.0), 10.0)

    # 5. Self-Contained Packed Anti-Aliased Signage Graphics (ZERO External Fonts!)
    def img_mat(key, name, img, rough=0.35, emit_str=0.0):
        m, nt, bsdf, _ = new_mat(name)
        tx = nt.nodes.new("ShaderNodeTexImage"); tx.image = img
        nt.links.new(tx.outputs["Color"], bsdf.inputs["Base Color"])
        bsdf.inputs["Roughness"].default_value = rough
        if emit_str > 0.0:
            nt.links.new(tx.outputs["Color"], bsdf.inputs["Emission Color"])
            bsdf.inputs["Emission Strength"].default_value = emit_str
        MATS[key] = m

    # A. South/East ENTER Fascia Sign (sleek dark bronze architectural plaque w/ Purdue Gold trim & bold cream lettering!)
    cv_en = Canvas("PGG_Sign_Enter_Tex", 512, 128, bg_rgb=(26, 24, 22))
    cv_en.border(8, (206, 174, 102))
    cv_en.text("ENTER", 256, 22, 11.8, (244, 240, 232))
    img_mat("sign_enter", "PGG_Mat_Sign_Enter", cv_en.to_image(), rough=0.38)

    # B. North EXIT Fascia Sign
    cv_ex = Canvas("PGG_Sign_Exit_Tex", 512, 128, bg_rgb=(26, 24, 22))
    cv_ex.border(8, (206, 174, 102))
    cv_ex.text("EXIT", 256, 22, 11.8, (244, 240, 232))
    img_mat("sign_exit", "PGG_Mat_Sign_Exit", cv_ex.to_image(), rough=0.38)

    # C. Overhead Clearance Bar ("CLEARANCE 7'-6"")
    cv_cl = Canvas("PGG_Clearance_Tex", 1024, 128, bg_rgb=(232, 182, 24))
    cv_cl.border(8, (22, 22, 24))
    cv_cl.text("MAX CLEARANCE  7'-6\"", 512, 28, 7.6, (20, 20, 22))
    img_mat("sign_clearance", "PGG_Mat_Clearance", cv_cl.to_image(), rough=0.36)

    # D. SW Plaza Monument Sign ("VISITOR PARKING / GRANT STREET GARAGE" matching sv_01!)
    cv_mn = Canvas("PGG_Monument_Tex", 512, 640, bg_rgb=(66, 78, 70))
    cv_mn.border(14, (196, 188, 170))
    cv_mn.rect(28, 28, 48, 150, (218, 184, 88))
    cv_mn.text("VISITOR", 270, 42, 7.5, (242, 240, 234))
    cv_mn.text("PARKING", 270, 114, 7.5, (242, 240, 234))
    cv_mn.rect(36, 198, 476, 206, (218, 184, 88))
    cv_mn.text("GRANT STREET", 256, 244, 5.4, (238, 236, 228))
    cv_mn.text("GARAGE  -  PGG", 256, 314, 5.0, (218, 188, 114))
    cv_mn.rect(48, 408, 464, 578, (30, 34, 38))
    cv_mn.text("OPEN  -  7'-6\"", 256, 446, 4.8, (112, 236, 134))
    cv_mn.text("120 N. GRANT ST", 256, 514, 3.8, (232, 230, 224))
    img_mat("sign_monument", "PGG_Mat_Monument", cv_mn.to_image(), rough=0.45, emit_str=0.06)

    # E. Elevator Lobby Directory Plaque
    cv_el = Canvas("PGG_ElevatorDir_Tex", 512, 320, bg_rgb=(20, 22, 26))
    cv_el.border(10, (206, 174, 104))
    cv_el.rect(14, 14, 498, 86, (34, 28, 18))
    cv_el.text("GRANT STREET GARAGE", 256, 32, 3.6, (226, 196, 122))
    cv_el.text("ELEVATOR LOBBY  -  PGG", 256, 114, 3.2, (244, 242, 236))
    cv_el.text("L1  EXIT TO UNION / GRANT ST", 256, 180, 2.3, (218, 188, 118))
    cv_el.text("L2-L4  COVERED   L5  ROOF", 256, 236, 2.3, (230, 228, 222))
    img_mat("sign_elev_dir", "PGG_Mat_ElevDir", cv_el.to_image(), rough=0.28, emit_str=0.35)

    # F. Level Column Wayfinding Plaques (L1..L5 color-coded!)
    for lv_i, (lv_lbl, lv_col) in enumerate((
        ("LEVEL 1", (214, 178, 72)),
        ("LEVEL 2", (76, 152, 214)),
        ("LEVEL 3", (88, 176, 110)),
        ("LEVEL 4", (214, 122, 62)),
        ("LEVEL 5", (184, 88, 92)),
    ), start=1):
        cv_lv = Canvas(f"PGG_Level_{lv_i}_Tex", 256, 256, bg_rgb=(22, 24, 28))
        cv_lv.border(8, lv_col)
        cv_lv.rect(12, 12, 244, 96, lv_col)
        cv_lv.text(lv_lbl, 128, 34, 4.6, (18, 20, 22))
        cv_lv.text("PGG", 128, 124, 6.2, (238, 236, 230))
        cv_lv.text("GRANT ST", 128, 198, 2.8, (218, 188, 118))
        img_mat(f"sign_lv{lv_i}", f"PGG_Mat_Level_{lv_i}", cv_lv.to_image(), rough=0.34, emit_str=0.25)

    # G. Overhead Garage Directional Sign ("EXIT / ELEVATORS")
    cv_dr = Canvas("PGG_Wayfinding_Tex", 512, 128, bg_rgb=(20, 22, 26))
    cv_dr.border(6, (206, 174, 104))
    cv_dr.text("EXIT  -  ELEVATORS  -  STAIRS", 256, 36, 2.7, (242, 240, 234))
    img_mat("sign_wayfind", "PGG_Mat_Wayfind", cv_dr.to_image(), rough=0.24, emit_str=0.85)


# ---------------------------------------------------------------------------
# 4. CLEAN MESH BUILDER (AUTOMATIC UV + ZERO-SAT HELPERS)
# ---------------------------------------------------------------------------
class MeshBuilder:
    def __init__(self, prefix, coll, parent):
        self.prefix = prefix
        self.coll = coll
        self.parent = parent
        self.bms = {}

    def _bm(self, mat_key):
        if mat_key not in self.bms:
            bm = bmesh.new()
            bm.loops.layers.uv.new("UVMap")
            self.bms[mat_key] = bm
        return self.bms[mat_key]

    def _auto_uv(self, bm, f):
        uvl = bm.loops.layers.uv.verify()
        n = f.normal
        if abs(n.z) > 0.7:
            for l in f.loops:
                l[uvl].uv = (l.vert.co.x, l.vert.co.y)
        else:
            t = Vector((-n.y, n.x, 0.0))
            t = t.normalized() if t.length > 1e-6 else Vector((1.0, 0.0, 0.0))
            for l in f.loops:
                l[uvl].uv = (l.vert.co.dot(t), l.vert.co.z)

    def quad(self, mat_key, pts, uv_rect=False, smooth=False):
        bm = self._bm(mat_key)
        vs = [bm.verts.new(Vector(p)) for p in pts]
        try:
            f = bm.faces.new(vs)
        except ValueError:
            return
        f.smooth = smooth
        if uv_rect:
            uvl = bm.loops.layers.uv.verify()
            for lp, uv in zip(f.loops, ((0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0))):
                lp[uvl].uv = uv
        else:
            f.normal_update()
            self._auto_uv(bm, f)

    def poly_flat(self, mat_key, pts_xy, z, flip=False):
        if len(pts_xy) < 3:
            return
        bm = self._bm(mat_key)
        pts = list(pts_xy[::-1]) if flip else list(pts_xy)
        vs = [bm.verts.new(Vector((p[0], p[1], z))) for p in pts]
        try:
            f = bm.faces.new(vs)
        except ValueError:
            return
        uvl = bm.loops.layers.uv.verify()
        for lp in f.loops:
            lp[uvl].uv = (lp.vert.co.x, lp.vert.co.y)

    def box_ax(self, mat_key, origin_xy, ax, ay, sx, sy, z0, z1, skip=()):
        if sx <= 1e-5 or sy <= 1e-5 or z1 <= z0 + 1e-5:
            return
        o = Vector((origin_xy[0], origin_xy[1]))
        a = Vector((ax[0], ax[1])) * sx
        b = Vector((ay[0], ay[1])) * sy
        c = [o, o + a, o + a + b, o + b]
        lo = [(p.x, p.y, z0) for p in c]
        hi = [(p.x, p.y, z1) for p in c]
        faces = {
            "bottom": [lo[0], lo[3], lo[2], lo[1]],
            "top":    [hi[0], hi[1], hi[2], hi[3]],
            "f0":     [lo[0], lo[1], hi[1], hi[0]],
            "f1":     [lo[1], lo[2], hi[2], hi[1]],
            "f2":     [lo[2], lo[3], hi[3], hi[2]],
            "f3":     [lo[3], lo[0], hi[0], hi[3]],
        }
        for k, fpts in faces.items():
            if k not in skip:
                self.quad(mat_key, fpts)

    def box(self, mat_key, x0, x1, y0, y1, z0, z1, skip=()):
        self.box_ax(mat_key, (x0, y0), (1.0, 0.0), (0.0, 1.0), x1 - x0, y1 - y0, z0, z1, skip=skip)

    def extrude_profile_ax(self, mat_key, origin_xy, ax, ay, depth, prof_uz):
        """Extrude a smooth 2D (u, z) polygon profile along +ay by `depth` (zero internal seams / zero SAT!)."""
        if depth <= 1e-5 or len(prof_uz) < 3:
            return
        o = Vector((origin_xy[0], origin_xy[1]))
        t = Vector((ax[0], ax[1]))
        d = Vector((ay[0], ay[1])) * depth
        bm = self._bm(mat_key)
        vf = [bm.verts.new(Vector((o.x + t.x * u, o.y + t.y * u, z))) for (u, z) in prof_uz]
        vb = [bm.verts.new(Vector((o.x + t.x * u + d.x, o.y + t.y * u + d.y, z))) for (u, z) in prof_uz]
        ff = bm.faces.new(vf); fb = bm.faces.new(list(reversed(vb)))
        ff.normal_update(); fb.normal_update()
        self._auto_uv(bm, ff); self._auto_uv(bm, fb)
        n = len(prof_uz)
        for k in range(n):
            kn = (k + 1) % n
            fs = bm.faces.new([vf[k], vf[kn], vb[kn], vb[k]])
            fs.normal_update()
            self._auto_uv(bm, fs)

    def cyl_z(self, mat_key, xc, yc, rad, z0, z1, segs=16, smooth=True):
        if rad <= 1e-5 or z1 <= z0 + 1e-5:
            return
        bm = self._bm(mat_key)
        vb = [bm.verts.new(Vector((xc + rad * math.cos(2 * math.pi * k / segs),
                                   yc + rad * math.sin(2 * math.pi * k / segs), z0))) for k in range(segs)]
        vt = [bm.verts.new(Vector((xc + rad * math.cos(2 * math.pi * k / segs),
                                   yc + rad * math.sin(2 * math.pi * k / segs), z1))) for k in range(segs)]
        fb = bm.faces.new(list(reversed(vb))); ft = bm.faces.new(vt)
        fb.normal_update(); ft.normal_update()
        self._auto_uv(bm, fb); self._auto_uv(bm, ft)
        for k in range(segs):
            kn = (k + 1) % segs
            f = bm.faces.new([vb[k], vb[kn], vt[kn], vt[k]])
            f.smooth = smooth
            f.normal_update()
            self._auto_uv(bm, f)

    def finalize(self):
        for mat_key, bm in self.bms.items():
            if not bm.faces:
                bm.free()
                continue
            bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
            me = bpy.data.meshes.new(f"{self.prefix}_{mat_key}")
            bm.to_mesh(me)
            bm.free()
            if mat_key in MATS:
                me.materials.append(MATS[mat_key])
            ob = bpy.data.objects.new(f"{self.prefix}_{mat_key}", me)
            self.coll.objects.link(ob)
            ob.parent = self.parent
        self.bms = {}


def add_native_area_light(coll, parent, name, x, y, z, sx, sy, energy, color=(1.0, 0.96, 0.90), rot_euler=(0.0, 0.0, 0.0)):
    ld = bpy.data.lights.new(name=name, type='AREA')
    ld.shape = 'RECTANGLE'; ld.size = sx; ld.size_y = sy
    ld.energy = energy; ld.color = color
    ob = bpy.data.objects.new(name=name, object_data=ld)
    ob.location = (x, y, z); ob.rotation_euler = rot_euler
    ob.visible_camera = False
    ob.visible_glossy = False
    ob.visible_transmission = False
    coll.objects.link(ob)
    ob.parent = parent
    return ob


def seg_frame(A, B):
    A, B = Vector((A[0], A[1])), Vector((B[0], B[1]))
    d = B - A
    L = d.length
    t = d / max(L, 1e-9)
    n = Vector((t.y, -t.x))
    return A, t, n, L


# ---------------------------------------------------------------------------
# 5. ARCHITECTURAL FACADE MODULE HELPERS (ARCHES, COFFERED SPANDRELS, PIERS!)
# ---------------------------------------------------------------------------
def add_facade_bay(mb, A, B, is_vehicular=False, sign_key=None, ground_curb=True):
    """Build ONE complete 5-level Grant St Garage facade bay (A -> B, outward = n, inward = -n)
    matching sv_01..11 & arsee_grant_street_garage.jpg with ZERO SAT coplanar overlaps!
      - L1 (0..3.60m): Twin shallow segmental brick arches w/ limestone arch soffits + dentil cornice!
      - L2..L4 (3.60..13.05m): 3 horizontal warm buff precast spandrels w/ recessed rectangular coffers!
      - L5 (13.05..14.55m): Shallow segmental red-brick arch parapet frieze framed in cream limestone!
    """
    A, t, n, L = seg_frame(A, B)
    inw = -n
    pad = 0.024  # strict 24mm clearance from adjacent brick piers -> ZERO SAT coplanar!
    u0, u1 = pad, L - pad
    bw = u1 - u0

    # --- A. GROUND LEVEL (L1: z = 0..3.52 m) — Smooth Shallow Segmental Brick Arches! ---
    um = 0.5 * (u0 + u1)
    mpw = 0.88
    z_sp_top = 3.36
    if is_vehicular:
        # Wide unobstructed 2-lane vehicular portal arch spanning full bay (matching sv_08 & sv_05!)
        n_ch = 12
        aw = u1 - u0
        arch_pts = [(u0 + (k / n_ch) * aw, 2.38 + 0.36 * (1.0 - (2.0 * (k / n_ch) - 1.0) ** 2)) for k in range(n_ch + 1)]
        # Smooth limestone arch voussoir soffit band (depth 0.44m from inw*0.02..0.46)
        v_bot = [(u, z) for (u, z) in arch_pts]
        v_top = [(u, z + 0.13) for (u, z) in reversed(arch_pts)]
        mb.extrude_profile_ax("lime", A + inw * 0.02, t, inw, 0.44, v_bot + v_top)
        # Smooth red-brick arch spandrel above voussoir (strictly inset 14mm above voussoir -> ZERO SAT!)
        b_bot = [(u, z + 0.145) for (u, z) in arch_pts]
        mb.extrude_profile_ax("brick", A + inw * 0.04, t, inw, 0.40, b_bot + [(u1, z_sp_top), (u0, z_sp_top)])
    else:
        # Twin shallow segmental brick arches divided by brick mullion pier + limestone impost!
        mb.box_ax("brick", A + t * (um - 0.5 * mpw) + inw * 0.04, t, inw, mpw, 0.40, 0.02, 2.02)
        mb.box_ax("lime",  A + t * (um - 0.5 * mpw - 0.04) + inw * 0.01, t, inw, mpw + 0.08, 0.46, 2.035, 2.20)
        # Low ground perimeter safety curbs strictly inside EACH arch opening (zero collision w/ mid-bay pier!)
        if ground_curb:
            mb.box_ax("lime", A + t * (u0 + 0.01) + inw * 0.08, t, inw, max(0.2, (um - 0.5 * mpw - 0.02) - (u0 + 0.01)), 0.34, 0.02, 0.56)
            mb.box_ax("lime", A + t * (um + 0.5 * mpw + 0.02) + inw * 0.08, t, inw, max(0.2, (u1 - 0.01) - (um + 0.5 * mpw + 0.02)), 0.34, 0.02, 0.56)
        # Twin smooth extruded curved arches + limestone voussoir soffits
        for (au0, au1) in ((u0, um - 0.5 * mpw - 0.015), (um + 0.5 * mpw + 0.015, u1)):
            aw = au1 - au0
            n_ch = 10
            arch_pts = [(au0 + (k / n_ch) * aw, 2.04 + 0.48 * (1.0 - (2.0 * (k / n_ch) - 1.0) ** 2)) for k in range(n_ch + 1)]
            v_bot = [(u, z) for (u, z) in arch_pts]
            v_top = [(u, z + 0.125) for (u, z) in reversed(arch_pts)]
            mb.extrude_profile_ax("lime", A + inw * 0.02, t, inw, 0.44, v_bot + v_top)
            b_bot = [(u, z + 0.140) for (u, z) in arch_pts]
            mb.extrude_profile_ax("brick", A + inw * 0.04, t, inw, 0.40, b_bot + [(au1, z_sp_top), (au0, z_sp_top)])
        # Brick spandrel over mid-bay impost (strictly between arches!)
        mb.box_ax("brick", A + t * (um - 0.5 * mpw) + inw * 0.04, t, inw, mpw, 0.40, 2.215, z_sp_top)

    # Signature cream limestone dentil cornice at top of L1 (strictly 40mm clear below L2 precast spandrel!)
    mb.box_ax("lime",  A + t * u0 + inw * 0.01, t, inw, bw, 0.46, z_sp_top + 0.015, z_sp_top + 0.14)
    # Bold exterior ENTER / EXIT fascia signage mounted on sleek 24mm dark-bronze backing frame!
    if sign_key is not None:
        sw_s = min(bw * 0.50, 5.2)
        su0, su1 = um - 0.5 * sw_s, um + 0.5 * sw_s
        mb.box_ax("frame", A + t * (su0 - 0.04) + n * 0.008, t, n, (su1 - su0) + 0.08, 0.024, 2.71, 3.35)
        p_s = A + n * 0.040
        mb.quad(sign_key, [
            (p_s.x + t.x * su0, p_s.y + t.y * su0, 2.74),
            (p_s.x + t.x * su1, p_s.y + t.y * su1, 2.74),
            (p_s.x + t.x * su1, p_s.y + t.y * su1, 3.32),
            (p_s.x + t.x * su0, p_s.y + t.y * su0, 3.32),
        ], uv_rect=True)

    # --- B. LEVELS 2, 3 & 4 — 3 Coffered Warm-Buff Precast Concrete Spandrel Bands! ---
    for lv_z in (LEVEL_Z[1], LEVEL_Z[2], LEVEL_Z[3]):
        mb.box_ax("precast", A + t * u0 + inw * 0.04, t, inw, bw, 0.34, lv_z - 0.06, lv_z + 0.16)
        mb.box_ax("precast", A + t * u0 + inw * 0.04, t, inw, bw, 0.34, lv_z + 1.06, lv_z + 1.32)
        mb.box_ax("precast_in", A + t * u0 + inw * 0.14, t, inw, bw, 0.24, lv_z + 0.172, lv_z + 1.048)
        for dv_f in (0.0, 0.5, 1.0):
            du = u0 + dv_f * bw
            dw = 0.28 if dv_f == 0.5 else 0.22
            da = max(u0 + 0.008, du - 0.5 * dw)
            db = min(u1 - 0.008, du + 0.5 * dw)
            mb.box_ax("precast", A + t * da + inw * 0.04, t, inw, db - da, 0.09, lv_z + 0.180, lv_z + 1.040)

    # --- C. LEVEL 5 TOP PARAPET — Smooth Shallow Segmental Brick Arch Frieze w/ Cream Limestone Trim! ---
    z5 = ROOF_Z
    mb.box_ax("precast", A + t * u0 + inw * 0.04, t, inw, bw, 0.38, z5 - 0.08, z5 + 0.24)
    n_top = 12
    top_pts = [(u0 + (k / n_top) * bw, z5 + 0.38 + 0.78 * (1.0 - (2.0 * (k / n_top) - 1.0) ** 2)) for k in range(n_top + 1)]
    # Smooth brick arch panel below curved limestone crown (strictly inset 14mm below crown!)
    b_top = [(u, z - 0.015) for (u, z) in reversed(top_pts)]
    mb.extrude_profile_ax("brick", A + inw * 0.06, t, inw, 0.34, [(u0, z5 + 0.255), (u1, z5 + 0.255)] + b_top)
    # Smooth curved limestone parapet crown above arch
    mb.extrude_profile_ax("lime", A + inw * 0.02, t, inw, 0.40, top_pts + [(u1, PARAPET_TOP), (u0, PARAPET_TOP)])


def add_brick_pier(mb, pt_xy, t, n, width=1.18, depth=0.68, z_top=PIER_TOP):
    """Full-height projecting Purdue red-brick structural pier w/ stepped Indiana limestone necking & pyramidal cap!"""
    inw = -n
    o = Vector((pt_xy[0], pt_xy[1])) - t * (0.5 * width) + n * 0.24
    mb.box_ax("brick", o, t, inw, width, depth, 0.00, z_top - 0.56)
    # Limestone mid-band & stepped cornice necking + pyramidal limestone pier cap
    mb.box_ax("lime", o - t * 0.05 + n * 0.05, t, inw, width + 0.10, depth + 0.10, z_top - 0.545, z_top - 0.38)
    mb.box_ax("brick", o + t * 0.02 - n * 0.02, t, inw, width - 0.04, depth - 0.04, z_top - 0.365, z_top - 0.18)
    mb.box_ax("lime", o - t * 0.07 + n * 0.07, t, inw, width + 0.14, depth + 0.14, z_top - 0.165, z_top)
    mb.box_ax("lime", o + t * 0.14 - n * 0.14, t, inw, width - 0.28, depth - 0.28, z_top + 0.014, z_top + 0.18)


def add_curtain_wall(mb, A, B, z0, z1, mullions=2, transoms=None, arched_top=False, inset=0.16):
    """Clean smoked-bronze curtain wall with zero SAT coplanar overlaps (strictly inset frames & recessed glass)."""
    A, t, n, L = seg_frame(A, B)
    inw = -n
    fw, fd = 0.075, 0.095
    p_fr = A + inw * inset
    # Outer vertical jambs + sill + head
    mb.box_ax("frame", p_fr + t * 0.02, t, inw, fw, fd, z0 + 0.02, z1 - 0.02)
    mb.box_ax("frame", p_fr + t * (L - 0.02 - fw), t, inw, fw, fd, z0 + 0.02, z1 - 0.02)
    mb.box_ax("frame", p_fr + t * (0.02 + fw + 0.01), t, inw, max(0.05, L - 2 * fw - 0.06), fd, z0 + 0.02, z0 + 0.02 + fw)
    mb.box_ax("frame", p_fr + t * (0.02 + fw + 0.01), t, inw, max(0.05, L - 2 * fw - 0.06), fd, z1 - 0.02 - fw, z1 - 0.02)
    # Interior vertical mullions + cleanly segmented horizontal transoms BETWEEN mullions (0/0 SAT at any tolerance!)
    m_edges = [0.02 + fw]
    for k in range(1, mullions + 1):
        uu = L * k / (mullions + 1) - 0.03
        mb.box_ax("frame", p_fr + t * uu + inw * 0.01, t, inw, 0.06, fd - 0.02, z0 + 0.03 + fw, z1 - 0.03 - fw)
        m_edges.extend([uu, uu + 0.06])
    m_edges.append(L - 0.02 - fw)
    t_list = transoms if transoms is not None else [3.55, 6.70, 9.85, 13.00, 15.80]
    for zt in t_list:
        if z0 + 0.30 < zt < z1 - 0.30:
            for si in range(0, len(m_edges), 2):
                ua, ub = m_edges[si] + 0.010, m_edges[si + 1] - 0.010
                if ub - ua > 0.05:
                    mb.box_ax("frame", p_fr + t * ua + inw * 0.020, t, inw, ub - ua, fd - 0.040, zt - 0.04, zt + 0.04)
    # Single-sheet recessed smoked-bronze glazing cleanly centered in frame
    p_gl = A + inw * (inset + 0.048)
    mb.quad("glass", [
        (p_gl.x + t.x * (0.02 + fw), p_gl.y + t.y * (0.02 + fw), z0 + 0.02 + fw),
        (p_gl.x + t.x * (L - 0.02 - fw), p_gl.y + t.y * (L - 0.02 - fw), z0 + 0.02 + fw),
        (p_gl.x + t.x * (L - 0.02 - fw), p_gl.y + t.y * (L - 0.02 - fw), z1 - 0.02 - fw),
        (p_gl.x + t.x * (0.02 + fw), p_gl.y + t.y * (0.02 + fw), z1 - 0.02 - fw),
    ])


# ---------------------------------------------------------------------------
# 6. CORNER TOWERS & PEDESTRIAN ENTRY PAVILIONS (SW, NW, SE, NE — 100% VERIFIED!)
# ---------------------------------------------------------------------------
def build_west_corner_tower(mb, corner="SW"):
    """Monumental SW or NW 3-faceted chamfered red-brick elevator/stair tower + gabled slate entry pavilion!
    Matches sv_01_sw_corner_hero.jpg, sv_04_nw_corner_tower.jpg & arsee_grant_street_garage.jpg 1:1!
    """
    is_sw = (corner == "SW")
    sy = 1.0 if is_sw else -1.0  # +1 for SW (runs North from Y0), -1 for NW (runs South from Y1)
    y_edge = Y0 if is_sw else Y1
    # Exact GIS OID 216 tower extents:
    # SW: X in [296.86..306.51], Y in [-292.57..-282.76]
    # NW: X in [296.36..306.13], Y in [-200.62..-190.73]
    x_out = 296.86 if is_sw else 296.36
    x_in  = 306.50 if is_sw else 306.12
    y_out = -292.57 if is_sw else -190.73
    y_in  = -282.76 if is_sw else -200.62
    H = TOWER_W_H

    # 1) Massive brick tower corner piers & solid masonry back/inner return walls sealing seamlessly to garage!
    # West projecting brick cheek pier (at y_in -> y_in - sy*3.8)
    y_w0, y_w1 = (y_in - 3.85, y_in) if is_sw else (y_in, y_in + 3.85)
    # South/North projecting brick cheek pier (at x_in - 3.65 -> x_in)
    x_s0, x_s1 = x_in - 3.65, x_in

    # Outer West wing brick pilasters + smoked-bronze glazed West shaft (z = 0.02..16.25)
    mb.box("brick", x_out, x_out + 1.05, y_w1 - 0.90 if is_sw else y_w0, y_w1 if is_sw else y_w0 + 0.90, 0.0, H)
    mb.box("brick", x_out, x_out + 1.05, y_w0 if is_sw else y_w1 - 0.90, y_w0 + 0.90 if is_sw else y_w1, 0.0, H)
    # Brick spandrel & crenellated parapet crown above West glass bay
    mb.box("brick", x_out, x_out + 1.05, y_w0 + 0.92, y_w1 - 0.92, 16.25, H)
    mb.box("lime",  x_out - 0.06, x_out + 1.10, y_w0 - 0.05, y_w1 + 0.05, H + 0.015, H + 0.24)
    # West side closing return wall into garage West facade (strictly non-overlapping w/ outer pilaster!)
    if is_sw:
        mb.box("brick", x_out + 1.065, X0 + 0.45, y_w1 - 0.65, y_w1, 0.0, H)
        add_curtain_wall(mb, (x_out, y_w1 - 0.92), (x_out, y_w0 + 0.92), 0.02, 16.23, mullions=1)
    else:
        mb.box("brick", x_out + 1.065, X0 + 0.45, y_w0, y_w0 + 0.65, 0.0, H)
        add_curtain_wall(mb, (x_out, y_w1 - 0.92), (x_out, y_w0 + 0.92), 0.02, 16.23, mullions=1)

    # Outer South/North wing brick pilasters + smoked-bronze glazed shaft (z = 0.02..16.25)
    y_sn0, y_sn1 = (y_out, y_out + 1.05) if is_sw else (y_out - 1.05, y_out)
    mb.box("brick", x_s0, x_s0 + 0.90, y_sn0, y_sn1, 0.0, H)
    mb.box("brick", x_s1 - 0.90, x_s1, y_sn0, y_sn1, 0.0, H)
    mb.box("brick", x_s0 + 0.92, x_s1 - 0.92, y_sn0, y_sn1, 16.25, H)
    mb.box("lime",  x_s0 - 0.05, x_s1 + 0.05, y_sn0 - 0.06, y_sn1 + 0.06, H + 0.015, H + 0.24)
    # East return wall closing South/North wing seamlessly into South/North garage facade (strictly non-overlapping!)
    if is_sw:
        mb.box("brick", x_s1 - 0.65, x_s1, y_out + 1.065, Y0 + 0.45, 0.0, H)
        add_curtain_wall(mb, (x_s0 + 0.92, y_out), (x_s1 - 0.92, y_out), 0.02, 16.23, mullions=1)
    else:
        mb.box("brick", x_s1 - 0.65, x_s1, Y1 - 0.45, y_out - 1.065, 0.0, H)
        add_curtain_wall(mb, (x_s1 - 0.92, y_out), (x_s0 + 0.92, y_out), 0.02, 16.23, mullions=1)

    # 2) Center 45°-chamfered 5-story smoked-bronze glass tower core connecting West & South/North wings!
    # Chamfered face runs between (x_out + 0.90, y_w0) and (x_s0, y_out + 0.90) for SW (and mirrored for NW!)
    if is_sw:
        pA = Vector((x_out + 0.95, y_w0))
        pB = Vector((x_s0, y_out + 0.95))
    else:
        pA = Vector((x_s0, y_out - 0.95))
        pB = Vector((x_out + 0.95, y_w1))
    _, tc, nc, Lc = seg_frame(pA, pB)
    inwc = -nc
    # Chamfered upper brick parapet crown (above z = 16.25 -> H - 0.35 crenellated step!) + square limestone medallion!
    mb.box_ax("brick", pA, tc, inwc, Lc, 0.65, 16.25, H - 0.35)
    mb.box_ax("lime",  pA - tc * 0.05 + nc * 0.04, tc, inwc, Lc + 0.10, 0.74, H - 0.335, H - 0.12)
    mb.box_ax("lime",  pA + tc * (0.5 * Lc - 0.35) + nc * 0.025, tc, nc, 0.70, 0.05, 17.15, 17.95)
    # 5-story smoked-bronze curtain wall on chamfered face above the gabled entry vestibule (z = 4.55..16.23)
    add_curtain_wall(mb, pA, pB, 4.55, 16.23, mullions=2, transoms=[6.70, 9.85, 13.00])
    # Ground-floor recessed glass double entry doors inside chamfered vestibule opening (z = 0.02..3.50)
    add_curtain_wall(mb, pA + inwc * 0.35, pB + inwc * 0.35, 0.02, 3.50, mullions=3, transoms=[2.45])

    # Tower roof cap & full-footprint interior dark ceiling soffit sealing top of SW/NW towers 100% light-tight!
    if is_sw:
        t_poly = [(x_out + 0.08, y_w1 - 0.08), (x_out + 0.08, y_w0 + 0.08), (pB.x, pB.y),
                  (x_s1 - 0.08, y_out + 0.08), (x_s1 - 0.08, y_in - 0.08)]
        mb.poly_flat("deck", t_poly, H - 0.85, flip=True)
        mb.poly_flat("plaster", t_poly, H - 0.92, flip=False)
        mb.box("brick", x_s1 - 0.55, x_s1 - 0.10, Y0 + 0.35, y_in - 0.10, ROOF_Z + 0.028, H - 0.35)
        mb.box("brick", X0 + 0.35, x_s1 - 0.57, y_in - 0.55, y_in - 0.10, ROOF_Z + 2.55, H - 0.35)
        mb.box("lime",  x_s1 - 0.58, x_s1 - 0.06, Y0 + 0.32, y_in - 0.06, H - 0.335, H - 0.12)
        mb.box("lime",  X0 + 0.32, x_s1 - 0.60, y_in - 0.58, y_in - 0.06, H - 0.335, H - 0.12)
    else:
        t_poly = [(x_out + 0.08, y_w0 + 0.08), (x_s1 - 0.08, y_in + 0.08), (x_s1 - 0.08, y_out - 0.08),
                  (pA.x, pA.y), (x_out + 0.08, y_w1 - 0.08)]
        mb.poly_flat("deck", t_poly, H - 0.85, flip=True)
        mb.poly_flat("plaster", t_poly, H - 0.92, flip=False)
        mb.box("brick", x_s1 - 0.55, x_s1 - 0.10, y_in + 0.10, Y1 - 0.35, ROOF_Z + 0.028, H - 0.35)
        mb.box("brick", X0 + 0.35, x_s1 - 0.57, y_in + 0.10, y_in + 0.55, ROOF_Z + 2.55, H - 0.35)
        mb.box("lime",  x_s1 - 0.58, x_s1 - 0.06, y_in + 0.06, Y1 - 0.32, H - 0.335, H - 0.12)
        mb.box("lime",  X0 + 0.32, x_s1 - 0.60, y_in + 0.06, y_in + 0.58, H - 0.335, H - 0.12)

    # 3) ICONIC GABLED SLATE-ROOFED BRICK PEDESTRIAN ENTRY PAVILION (sv_01, sv_04, arsee_grant_street_garage.jpg!)
    # Projects outward along nc from chamfered face pA..pB (depth 2.85 m, width Lc, eave z = 3.55 m, ridge z = 6.15 m!)
    pv_d = 2.75
    pv_fA = pA + nc * pv_d
    pv_fB = pB + nc * pv_d
    # 2 square front brick piers supporting gabled entry canopy + limestone plinths & capitals
    for pt_p in (pv_fA, pv_fB - tc * 0.62):
        mb.box_ax("lime",  pt_p, tc, inwc, 0.62, 0.62, 0.00, 0.42)
        mb.box_ax("brick", pt_p + tc * 0.02 + inwc * 0.02, tc, inwc, 0.58, 0.58, 0.435, 3.35)
        mb.box_ax("lime",  pt_p - tc * 0.03 + nc * 0.03, tc, inwc, 0.68, 0.68, 3.365, 3.56)
    # Front lintel beam & warm white plaster entry soffit (strictly 15mm clear below lintel -> ZERO SAT!)
    mb.box_ax("lime", pv_fA, tc, inwc, Lc, 0.58, 3.575, 3.85)
    mb.box_ax("plaster", pA + nc * (pv_d - 0.45), tc, inwc, Lc, pv_d - 0.50, 3.46, 3.56)
    for uf_l in (0.28, 0.72):
        lp = pv_fA + tc * (Lc * uf_l) + nc * 0.04
        mb.box_ax("steel_dark", lp - tc * 0.10, tc, nc, 0.20, 0.14, 3.88, 4.30)
        mb.box_ax("led_warm", lp - tc * 0.07 + nc * 0.145, tc, nc, 0.14, 0.03, 3.94, 4.24)
    # Smooth extruded triangular brick front gable + pitched dark charcoal slate gable roof + smooth limestone raking cornice!
    pm_f = 0.5 * (pv_fA + pv_fB)
    pm_b = 0.5 * (pA + pB)
    z_eave, z_ridge = 3.86, 6.20
    mb.extrude_profile_ax("brick", pv_fA, tc, inwc, 0.40, [(0.02, z_eave), (Lc - 0.02, z_eave), (0.5 * Lc, z_ridge)])
    # Crisp smooth extruded limestone raking cornice bargeboard framing both gable slopes (zero misalignment on SW/NW!)
    mb.extrude_profile_ax("lime", pv_fA + nc * 0.04, tc, inwc, 0.50, [
        (-0.22, z_eave - 0.08), (0.5 * Lc, z_ridge + 0.14), (Lc + 0.22, z_eave - 0.08),
        (Lc + 0.22, z_eave + 0.10), (0.5 * Lc, z_ridge + 0.32), (-0.22, z_eave + 0.10),
    ])
    # Left & right pitched dark slate roof slopes
    for side_p, side_b in ((pv_fA - tc * 0.20, pA - tc * 0.20), (pv_fB + tc * 0.20, pB + tc * 0.20)):
        mb.quad("slate_roof", [
            (side_p.x, side_p.y, z_eave - 0.04), (side_b.x, side_b.y, z_eave - 0.04),
            (pm_b.x, pm_b.y, z_ridge + 0.13), (pm_f.x, pm_f.y, z_ridge + 0.13),
        ])


def build_east_corner_towers(mb):
    """Build exact SE 45°-chamfered glazed stair tower (sv_09) & NE recessed solid brick corner bastion (sv_07)!"""
    # 1) SE 45°-CHAMFERED GLAZED STAIR TOWER (GIS OID 216: X in [364.2..371.75], Y in [-290.39..-282.79], H = 18.40m!)
    H_se = TOWER_SE_H
    p_s = Vector((369.10, -290.39))
    p_e = Vector((371.75, -287.76))
    # South-East brick wing piers connecting seamlessly to South & East garage facades!
    mb.box("brick", 364.20, 366.35, -289.20, -287.55, 0.0, H_se)
    mb.box("brick", 368.10, 369.50, -284.95, -282.78, 0.0, H_se)
    # Limestone caps on South & East wing piers
    mb.box("lime", 364.14, 366.40, -289.26, -287.50, H_se + 0.015, H_se + 0.24)
    mb.box("lime", 368.04, 369.56, -285.00, -282.72, H_se + 0.015, H_se + 0.24)
    # 45°-chamfered brick flank walls + smoked-bronze glazed SE corner curtain wall!
    _, t_se, n_se, L_se = seg_frame(p_s, p_e)
    inw_se = -n_se
    # Flanking brick tower piers strictly clear of chamfered glass curtain wall (ZERO brick/frame SAT!)
    mb.box_ax("brick", p_s - t_se * 0.92, t_se, inw_se, 0.90, 2.20, 0.0, H_se)
    mb.box_ax("brick", p_e + t_se * 0.02, t_se, inw_se, 0.90, 2.20, 0.0, H_se)
    # AIRTIGHT diagonal brick closure walls sealing SE South & East wing piers seamlessly into chamfered piers (ZERO light leaks & ZERO SAT!)
    for (ca_pt, cb_pt) in ((Vector((366.36, -289.18)), p_s - t_se * 0.93),
                           (p_e + t_se * 0.93, Vector((369.48, -284.96)))):
        cA, tc_c, nc_c, Lc_c = seg_frame(ca_pt, cb_pt)
        mb.box_ax("brick", cA + tc_c * 0.02, tc_c, -nc_c, max(0.2, Lc_c - 0.04), 0.78, 0.014, H_se - 0.014)
        mb.box_ax("lime",  cA + tc_c * 0.02 + nc_c * 0.03, tc_c, -nc_c, max(0.2, Lc_c - 0.04), 0.84, H_se + 0.026, H_se + 0.23)
    # Upper brick crown parapet & limestone coping + square medallion matching sv_09!
    mb.box_ax("brick", p_s + t_se * 0.12, t_se, inw_se, L_se - 0.24, 0.70, 15.60, H_se)
    mb.box_ax("lime",  p_s - t_se * 0.94 + n_se * 0.05, t_se, inw_se, L_se + 1.88, 2.35, H_se + 0.015, H_se + 0.24)
    mb.box_ax("lime",  p_s + t_se * (0.5 * L_se - 0.35) + n_se * 0.03, t_se, n_se, 0.70, 0.05, 16.50, 17.30)
    # 5-story smoked-bronze curtain-wall glass bay on SE chamfered face!
    add_curtain_wall(mb, p_s + t_se * 0.12, p_e - t_se * 0.12, 0.02, 15.58, mullions=1, transoms=[3.55, 6.70, 9.85, 13.00])
    # Seal SE tower roof + ceiling soffit & inner shaft above roof deck (100% light-tight!)
    se_poly = [(364.25, -289.15), (p_s.x, p_s.y), (p_e.x, p_e.y), (369.45, -282.85), (364.25, -282.85)]
    mb.poly_flat("deck", se_poly, H_se - 0.75, flip=True)
    mb.poly_flat("plaster", se_poly, H_se - 0.82, flip=False)
    mb.box("brick", 364.25, 369.40, -283.35, -282.85, 14.55, H_se - 0.30)
    mb.box("brick", 364.28, 364.75, -289.10, -283.37, 14.55, H_se - 0.30)
    mb.box("lime",  364.28, 369.45, -283.40, -282.80, H_se - 0.285, H_se - 0.10)
    mb.box("lime",  364.28, 364.80, -289.15, -283.42, H_se - 0.285, H_se - 0.10)

    # 2) NE RECESSED SOLID BRICK CORNER BASTION (exact GIS OID 216 notch — sealed airtight on roof deck!)
    H_ne = TOWER_NE_H
    mb.box("brick", 363.70, 364.35, -199.73, -194.32, 0.0, H_ne)
    mb.box("brick", 363.70, 369.28, -200.40, -199.75, 0.0, H_ne)
    mb.box("brick", 363.70, 369.28, -205.60, -205.00, 0.0, H_ne)
    mb.box("brick", 369.30, 369.90, -205.60, -199.75, 0.0, H_ne)
    mb.box("brick", 358.20, 364.35, -194.30, -193.70, 0.0, H_ne)
    mb.box("brick", 358.20, 358.80, -205.60, -194.32, 13.07, H_ne)
    mb.box("brick", 358.82, 363.68, -205.60, -205.00, 13.07, H_ne)
    # Stepped limestone coping cleanly partitioned around entire NE bastion perimeter (zero overlap!)
    mb.box("lime", 358.12, 364.42, -194.38, -193.62, H_ne + 0.015, H_ne + 0.24)
    mb.box("lime", 363.62, 364.42, -199.66, -194.40, H_ne + 0.015, H_ne + 0.24)
    mb.box("lime", 363.62, 369.20, -200.48, -199.68, H_ne + 0.015, H_ne + 0.24)
    mb.box("lime", 369.22, 369.98, -205.68, -199.68, H_ne + 0.015, H_ne + 0.24)
    mb.box("lime", 358.12, 358.88, -205.68, -194.40, H_ne + 0.015, H_ne + 0.24)
    mb.box("lime", 358.90, 369.20, -205.68, -204.92, H_ne + 0.015, H_ne + 0.24)
    mb.poly_flat("deck", [(358.5, -205.4), (369.6, -205.4), (369.6, -199.9), (363.9, -199.9), (363.9, -193.9), (358.5, -193.9)], H_ne - 0.65)


# ---------------------------------------------------------------------------
# 7. EXTERIOR SHELL BUILDER (ALL 4 ELEVATIONS, 4 CORNER TOWERS, SIGNAGE, ROOF)
# ---------------------------------------------------------------------------
def build_exterior(coll, root):
    mb = MeshBuilder("PGG_Ext", coll, root)

    # 1) WEST FACADE ON N. GRANT ST (7 bays between SW & NW towers: y = -282.76 .. -200.62, sv_02 & sv_03!)
    yw0, yw1 = -282.76, -200.62
    n_bw = 7
    dw_y = (yw1 - yw0) / n_bw
    for k in range(n_bw):
        ya = yw0 + k * dw_y
        yb = yw0 + (k + 1) * dw_y
        # Outward normal = (-1, 0) -> segment runs North-to-South (yb -> ya)!
        add_facade_bay(mb, (X0, yb - 0.59), (X0, ya + 0.59), is_vehicular=False, ground_curb=True)
        if k > 0:
            add_brick_pier(mb, (X0, ya), Vector((0.0, -1.0)), Vector((-1.0, 0.0)))

    # 2) EAST FACADE ON ANDREW PL (8 bays between SE & NE towers: y = -282.80 .. -205.60, sv_07, sv_09, sv_10, sv_11!)
    ye0, ye1 = -282.80, -205.60
    n_be = 8
    de_y = (ye1 - ye0) / n_be
    for k in range(n_be):
        ya = ye0 + k * de_y
        yb = ye0 + (k + 1) * de_y
        # Outward normal = (+1, 0) -> segment runs South-to-North (ya -> yb)!
        is_se_enter = (k == 0)  # Secondary Andrew Pl ENTER portal verified in sv_09!
        add_facade_bay(mb, (X1, ya + 0.59), (X1, yb - 0.59), is_vehicular=is_se_enter,
                       sign_key="sign_enter" if is_se_enter else None, ground_curb=not is_se_enter)
        if k > 0:
            add_brick_pier(mb, (X1, ya), Vector((0.0, 1.0)), Vector((1.0, 0.0)))

    # 3) SOUTH FACADE (4 bays between SW & SE towers: x = 306.50 .. 364.20, sv_01, sv_08, arsee!)
    xs0, xs1 = 306.50, 364.20
    n_bs = 4
    ds_x = (xs1 - xs0) / n_bs
    for k in range(n_bs):
        xa = xs0 + k * ds_x
        xb = xs0 + (k + 1) * ds_x
        # Outward normal = (0, -1) -> segment runs West-to-East (xa -> xb)!
        is_main_enter = (k == 1)  # Bay 2 = Main 2-lane South ENTER vehicular portal (sv_08!)
        add_facade_bay(mb, (xa + 0.59, Y0), (xb - 0.59, Y0), is_vehicular=is_main_enter,
                       sign_key="sign_enter" if is_main_enter else None, ground_curb=not is_main_enter)
        if k > 0:
            add_brick_pier(mb, (xa, Y0), Vector((1.0, 0.0)), Vector((0.0, -1.0)))

    # 4) NORTH FACADE ON W. NORTH ST (4 bays between NW & NE towers: x = 306.12 .. 358.20, sv_04, sv_05, sv_06!)
    xn0, xn1 = 306.12, 358.20
    n_bn = 4
    dn_x = (xn1 - xn0) / n_bn
    for k in range(n_bn):
        xa = xn0 + k * dn_x
        xb = xn0 + (k + 1) * dn_x
        # Outward normal = (0, +1) -> segment runs East-to-West (xb -> xa)!
        is_main_exit = (k == 2)  # Bay 3 = Main 2-lane North EXIT vehicular portal (sv_05, sv_06!)
        add_facade_bay(mb, (xb - 0.59, Y1), (xa + 0.59, Y1), is_vehicular=is_main_exit,
                       sign_key="sign_exit" if is_main_exit else None, ground_curb=not is_main_exit)
        if k > 0:
            add_brick_pier(mb, (xa, Y1), Vector((-1.0, 0.0)), Vector((0.0, 1.0)))

    # 5) ALL 4 VERIFIED CORNER TOWERS (SW, NW, SE, NE)
    build_west_corner_tower(mb, "SW")
    build_west_corner_tower(mb, "NW")
    build_east_corner_towers(mb)

    # 6) SW PLAZA MONUMENT SIGN ("VISITOR PARKING / GRANT STREET GARAGE" — verified in sv_01 & arsee!)
    mx_s, my_s = 310.2, -291.6
    mb.box("brick", mx_s - 1.15, mx_s + 1.15, my_s - 0.42, my_s + 0.42, 0.00, 0.72)
    mb.box("lime",  mx_s - 1.22, mx_s + 1.22, my_s - 0.48, my_s + 0.48, 0.735, 0.90)
    mb.box("mon_green", mx_s - 1.08, mx_s + 1.08, my_s - 0.34, my_s + 0.34, 0.915, 3.15)
    mb.box("lime",  mx_s - 1.14, mx_s + 1.14, my_s - 0.39, my_s + 0.39, 3.165, 3.30)
    mb.quad("sign_monument", [(mx_s - 1.02, my_s - 0.365, 0.96), (mx_s + 1.02, my_s - 0.365, 0.96),
                              (mx_s + 1.02, my_s - 0.365, 3.10), (mx_s - 1.02, my_s - 0.365, 3.10)], uv_rect=True)
    mb.quad("sign_monument", [(mx_s + 1.02, my_s + 0.365, 0.96), (mx_s - 1.02, my_s + 0.365, 0.96),
                              (mx_s - 1.02, my_s + 0.365, 3.10), (mx_s + 1.02, my_s + 0.365, 3.10)], uv_rect=True)

    # 6b) NORTH W. NORTH ST LOW BRICK LANDSCAPE RETAINING WALLS (flanking North EXIT & planter bays, sv_05 & sv_06!)
    for (wx0, wx1) in ((306.8, 331.4), (345.9, 357.8)):
        mb.box("brick", wx0, wx1, Y1 + 0.85, Y1 + 1.28, 0.00, 0.68)
        mb.box("lime",  wx0 - 0.05, wx1 + 0.05, Y1 + 0.80, Y1 + 1.33, 0.695, 0.82)
        # End return cheek into facade pier (strictly 15mm clear of main wall & cap!)
        for r_x in (wx0, wx1 - 0.42):
            mb.box("brick", r_x, r_x + 0.42, Y1 + 0.25, Y1 + 0.835, 0.00, 0.68)
            mb.box("lime",  r_x - 0.04, r_x + 0.46, Y1 + 0.22, Y1 + 0.785, 0.695, 0.82)

    # 7) LEVEL 5 ROOFTOP TWIN-HEAD PARKING LIGHT POLES (12 poles in 3x4 grid matching esri_z19_aerial_pgg.jpg & arsee!)
    for px_l in (318.2, 334.75, 351.3):
        for py_l in (-274.0, -252.0, -230.0, -208.0):
            mb.cyl_z("col_conc", px_l, py_l, 0.28, ROOF_Z + 0.028, ROOF_Z + 0.85, segs=12)
            mb.cyl_z("steel_dark", px_l, py_l, 0.085, ROOF_Z + 0.865, ROOF_Z + 7.20, segs=10)
            mb.box("steel_dark", px_l - 0.85, px_l + 0.85, py_l - 0.07, py_l + 0.07, ROOF_Z + 7.12, ROOF_Z + 7.26)
            for dx_h in (-0.70, 0.70):
                mb.box("steel_dark", px_l + dx_h - 0.22, px_l + dx_h + 0.22, py_l - 0.16, py_l + 0.16, ROOF_Z + 7.06, ROOF_Z + 7.22)
                mb.box("led_strip",  px_l + dx_h - 0.18, px_l + dx_h + 0.18, py_l - 0.12, py_l + 0.12, ROOF_Z + 7.015, ROOF_Z + 7.045)

    mb.finalize()


# ---------------------------------------------------------------------------
# 8. COMPLETE WALKABLE / DRIVEABLE MULTI-LEVEL INTERIOR BUILDER (L1-L5!)
# ---------------------------------------------------------------------------
def build_interior(coll, root):
    mb = MeshBuilder("PGG_Int", coll, root)

    # Helper: rectangular floor slab with cutouts for the 2 staggered central ramps + NE corner notch!
    def add_deck_slab(z_top, is_ground=False, is_roof=False):
        z0 = -0.14 if is_ground else (z_top - SLAB_T)
        # Strictly inset 50cm inside X0/X1/Y0/Y1 so perimeter clears facade inner wall (inw*0.46) by 40mm -> ZERO SAT!
        xa, xb = X0 + 0.50, X1 - 0.50
        ya, yb = Y0 + 0.50, Y1 - 0.50
        holes = [(363.65, xb + 0.5, -199.85, yb + 0.5)]  # NE GIS corner notch cleanly inset 50mm from brick!
        holes.append((xa - 0.5, 306.48, ya - 0.5, -282.78))
        holes.append((xa - 0.5, 306.10, -200.62, yb + 0.5))
        if not is_ground:
            holes.append((365.05, 368.35, -288.15, -284.05))  # SE glazed stairwell shaft cutout (walkable!)
            holes.append((RAMP_W[0], RAMP_W[1], RAMP_W[2], RAMP_W[3]))
            holes.append((RAMP_E[0], RAMP_E[1], RAMP_E[2], RAMP_E[3]))
        xs = sorted({xa, xb, *[h[0] for h in holes if xa < h[0] < xb], *[h[1] for h in holes if xa < h[1] < xb]})
        ys = sorted({ya, yb, *[h[2] for h in holes if ya < h[2] < yb], *[h[3] for h in holes if ya < h[3] < yb]})
        nx, ny = len(xs) - 1, len(ys) - 1
        filled = [[not any(h[0] < 0.5 * (xs[i] + xs[i + 1]) < h[1] and h[2] < 0.5 * (ys[j] + ys[j + 1]) < h[3] for h in holes)
                   for j in range(ny)] for i in range(nx)]
        for i in range(nx):
            for j in range(ny):
                if not filled[i][j]:
                    continue
                # Skip shared internal side faces between adjacent slab cells -> 100% clean watertight deck, ZERO same-mat SAT!
                skip = []
                if j > 0 and filled[i][j - 1]:
                    skip.append("f0")
                if i + 1 < nx and filled[i + 1][j]:
                    skip.append("f1")
                if j + 1 < ny and filled[i][j + 1]:
                    skip.append("f2")
                if i > 0 and filled[i - 1][j]:
                    skip.append("f3")
                mb.box("deck", xs[i], xs[i + 1], ys[j], ys[j + 1], z0, z_top, skip=tuple(skip))

    # 1) ALL 5 DECK SLABS (L1..L5) + DOUBLE-TEE CEILING RIBS + DEEP GIRDERS + STRUCTURAL COLUMNS + STRIPING!
    col_xs = [312.4, 323.8, 334.75, 345.7, 357.1]
    col_ys = [-278.0, -267.0, -256.0, -245.0, -234.0, -223.0, -212.0, -202.0]

    for lv_idx, z_lv in enumerate(LEVEL_Z):
        is_g = (lv_idx == 0)
        is_r = (lv_idx == 4)
        add_deck_slab(z_lv, is_ground=is_g, is_roof=is_r)

        # Structural columns + painted safety-yellow corner bumpers + Purdue Level wayfinding plaques (L1..L4)!
        if not is_r:
            z_next = LEVEL_Z[lv_idx + 1]
            z_ceil = z_next - SLAB_T
            for cx in col_xs:
                for cy in col_ys:
                    # Skip columns sitting inside ramp wells
                    if (RAMP_W[0] - 0.3 < cx < RAMP_W[1] + 0.3 and RAMP_W[2] - 0.3 < cy < RAMP_W[3] + 0.3):
                        continue
                    if (RAMP_E[0] - 0.3 < cx < RAMP_E[1] + 0.3 and RAMP_E[2] - 0.3 < cy < RAMP_E[3] + 0.3):
                        continue
                    if cx > 362.5 and cy > -201.0:
                        continue
                    mb.box("col_conc", cx - 0.34, cx + 0.34, cy - 0.34, cy + 0.34, z_lv + 0.012, z_ceil - 0.435)
                    # Painted safety-yellow bumper band (strictly 14mm proud -> 0 SAT!)
                    mb.box("safety_yel", cx - 0.356, cx + 0.356, cy - 0.356, cy + 0.356, z_lv + 0.14, z_lv + 1.18)
                    # Color-coded Purdue LEVEL 1-4 // PGG wayfinding plaque on West & East column faces!
                    pl_mat = f"sign_lv{lv_idx + 1}"
                    mb.quad(pl_mat, [(cx - 0.365, cy + 0.24, z_lv + 1.48), (cx - 0.365, cy - 0.24, z_lv + 1.48),
                                     (cx - 0.365, cy - 0.24, z_lv + 2.02), (cx - 0.365, cy + 0.24, z_lv + 2.02)], uv_rect=True)
                    mb.quad(pl_mat, [(cx + 0.365, cy - 0.24, z_lv + 1.48), (cx + 0.365, cy + 0.24, z_lv + 1.48),
                                     (cx + 0.365, cy + 0.24, z_lv + 2.02), (cx + 0.365, cy - 0.24, z_lv + 2.02)], uv_rect=True)
            # Deep precast inverted-T girders spanning N-S along column lines + non-intersecting transverse double-tee ribs!
            for cx in col_xs:
                mb.box("ceil_conc", cx - 0.26, cx + 0.26, Y0 + 1.2, Y1 - 1.2, z_ceil - 0.42, z_ceil - 0.008)
            # Transverse double-tee ceiling ribs strictly segmented BETWEEN girders & clamped inside NE GIS notch!
            rib_spans = [(X0 + 1.2, 312.10), (312.70, 323.50), (346.00, 356.80), (357.40, X1 - 1.2)]
            for cy_r in range(-282, -196, 5):
                for (rx_a, rx_b) in rib_spans:
                    xb_cl = min(rx_b, 363.40) if cy_r > -200.5 else rx_b
                    if xb_cl > rx_a + 0.5:
                        mb.box("ceil_conc", rx_a, xb_cl, cy_r - 0.10, cy_r + 0.10, z_ceil - 0.26, z_ceil - 0.008)
            # Overhead vapor-tight linear LED garage light bars cleanly hung below ceiling (ZERO coplanar w/ ribs!)
            for ax_l in (309.2, 321.5, 348.0, 360.2):
                for ay_l in range(-278, -200, 12):
                    mb.box("steel_dark", ax_l - 0.14, ax_l + 0.14, ay_l - 1.35, ay_l + 1.35, z_ceil - 0.34, z_ceil - 0.28)
                    mb.box("led_strip",  ax_l - 0.10, ax_l + 0.10, ay_l - 1.25, ay_l + 1.25, z_ceil - 0.38, z_ceil - 0.352)
            # Overhead backlit directional wayfinding signs ("EXIT - ELEVATORS - STAIRS") in West & East main aisles
            for ax_w in (309.2, 360.2):
                for ay_w in (-268.0, -242.0, -216.0):
                    mb.box("steel_dark", ax_w - 1.15, ax_w + 1.15, ay_w - 0.05, ay_w + 0.05, z_ceil - 0.62, z_ceil - 0.18)
                    mb.quad("sign_wayfind", [(ax_w - 1.10, ay_w - 0.065, z_ceil - 0.59), (ax_w + 1.10, ay_w - 0.065, z_ceil - 0.59),
                                             (ax_w + 1.10, ay_w - 0.065, z_ceil - 0.21), (ax_w - 1.10, ay_w - 0.065, z_ceil - 0.21)], uv_rect=True)
                    mb.quad("sign_wayfind", [(ax_w + 1.10, ay_w + 0.065, z_ceil - 0.59), (ax_w - 1.10, ay_w + 0.065, z_ceil - 0.59),
                                             (ax_w - 1.10, ay_w + 0.065, z_ceil - 0.21), (ax_w + 1.10, ay_w + 0.065, z_ceil - 0.21)], uv_rect=True)

        # Crisp White Parking Stall Striping, Blue ADA Bays, Concrete Wheel Stops & Directional Arrows (+14mm above deck -> 0 SAT!)
        zs = z_lv + 0.014
        # 6 N-S stall rows matching esri_z19_aerial_pgg.jpg: West wall, W-island (2 sides), E-island (2 sides), East wall!
        stall_rows = [
            (X0 + 0.85,  X0 + 5.65, -278.0, -204.0, +1),   # West perimeter stalls
            (313.4,      318.1,     -274.0, -208.0, -1),   # West-center island west stalls
            (318.3,      323.0,     -274.0, -208.0, +1),   # West-center island east stalls
            (346.5,      351.2,     -274.0, -208.0, -1),   # East-center island west stalls
            (351.4,      356.1,     -274.0, -208.0, +1),   # East-center island east stalls
            (X1 - 5.65,  X1 - 0.85, -278.0, -208.0, -1),   # East perimeter stalls
        ]
        for (sx0, sx1, sy0, sy1, wheel_side) in stall_rows:
            # Continuous spine line (cross-stall ticks stop strictly 0.075m clear of spine -> ZERO striping SAT!)
            sp_x = sx0 if wheel_side > 0 else sx1
            cx0 = (sx0 + 0.075) if wheel_side > 0 else sx0
            cx1 = sx1 if wheel_side > 0 else (sx1 - 0.075)
            mb.box("stripe_w", sp_x - 0.06, sp_x + 0.06, sy0, sy1, zs, zs + 0.008)
            n_st = int((sy1 - sy0) / 2.85)
            for ks in range(n_st + 1):
                yy = sy0 + ks * 2.85
                is_ada = (sx0 < 306.0 and (yy < -268.0 or yy > -214.0))
                st_m = "stripe_ada" if is_ada else "stripe_w"
                mb.box(st_m, cx0, cx1, yy - 0.06, yy + 0.06, zs, zs + 0.008)
                # Concrete wheel stop inside every 2nd stall (and all ADA stalls!) — strictly clear of striping top!
                if ks < n_st and (ks % 2 == 0 or is_ada):
                    wx = sx0 + 0.72 if wheel_side > 0 else sx1 - 0.72
                    mb.box("col_conc", wx - 0.09, wx + 0.09, yy + 0.55, yy + 2.30, z_lv + 0.026, z_lv + 0.155)
                    if is_ada:
                        mb.box("stripe_ada", 0.5 * (sx0 + sx1) - 0.45, 0.5 * (sx0 + sx1) + 0.45, yy + 0.95, yy + 1.85, zs, zs + 0.010)
        # Painted white directional drive-aisle arrows strictly inside the clean open drive aisles (zero shaft/head overlap!)
        for (ax_a, ay_a, dy_a) in ((309.5, -264.0, 1.0), (309.5, -220.0, 1.0),
                                   (360.0, -220.0, -1.0), (360.0, -264.0, -1.0)):
            mb.box("stripe_w", ax_a - 0.14, ax_a + 0.14, ay_a - 1.4, ay_a + 1.4, zs, zs + 0.008)
            tip_y = ay_a + dy_a * 2.35
            base_y = ay_a + dy_a * 1.42
            mb.quad("stripe_w", [(ax_a - 0.55, base_y, zs + 0.008), (ax_a + 0.55, base_y, zs + 0.008),
                                 (ax_a, tip_y, zs + 0.008), (ax_a - 0.01, tip_y, zs + 0.008)])

    # 2) TWIN STAGGERED CONTINUOUS SLOPED VEHICULAR RAMPS (L1->L2->L3->L4->L5!) + CONTINUOUS RAMP PARAPET WALLS!
    for lv_idx in range(4):
        za, zb = LEVEL_Z[lv_idx], LEVEL_Z[lv_idx + 1]
        # West-center ramp rises South (y=RAMP_W[2]) -> North (y=RAMP_W[3])!
        rx0, rx1, ry0, ry1 = RAMP_W
        mb.quad("deck_ramp", [(rx0 + 0.08, ry0, za + 0.012), (rx1 - 0.08, ry0, za + 0.012),
                              (rx1 - 0.08, ry1, zb + 0.012), (rx0 + 0.08, ry1, zb + 0.012)])
        mb.quad("ceil_conc", [(rx0 + 0.08, ry1, zb - SLAB_T), (rx1 - 0.08, ry1, zb - SLAB_T),
                              (rx1 - 0.08, ry0, za - SLAB_T), (rx0 + 0.08, ry0, za - SLAB_T)])
        # East-center ramp rises North (y=RAMP_E[3]) -> South (y=RAMP_E[2])!
        ex0, ex1, ey0, ey1 = RAMP_E
        mb.quad("deck_ramp", [(ex0 + 0.08, ey1, za + 0.012), (ex1 - 0.08, ey1, za + 0.012),
                              (ex1 - 0.08, ey0, zb + 0.012), (ex0 + 0.08, ey0, zb + 0.012)])
        mb.quad("ceil_conc", [(ex0 + 0.08, ey0, zb - SLAB_T), (ex1 - 0.08, ey0, zb - SLAB_T),
                              (ex1 - 0.08, ey1, za - SLAB_T), (ex0 + 0.08, ey1, za - SLAB_T)])
        # Continuous ramp-wall LED guide strips (1 per ramp flight, strictly 12mm proud of parapet!)
        for (px0, px1, py0, py1, z_s, z_n) in ((rx0, rx1, ry0, ry1, za, zb), (ex0, ex1, ey0, ey1, zb, za)):
            for sx_w in (px0 - 0.24, px1 + 0.02):
                lx0 = (sx_w + 0.232) if sx_w < px0 else (sx_w - 0.036)
                lx1 = (sx_w + 0.256) if sx_w < px0 else (sx_w - 0.012)
                mb.box("led_strip", lx0, lx1, py0 + 2.0, py1 - 2.0,
                       0.5 * (z_s + z_n) + 1.15, 0.5 * (z_s + z_n) + 1.25)
    # 4 single full-height continuous precast ramp-well parapet walls (ZERO stacked wall SAT!)
    for (px0, px1, py0, py1) in (RAMP_W, RAMP_E):
        for sx_w in (px0 - 0.24, px1 + 0.02):
            mb.box("precast", sx_w, sx_w + 0.22, py0, py1, 0.018, ROOF_Z + 1.25)
    # Level 5 Roof Ramp Well Safety Parapet End-Walls (strictly clear of side parapet ends!)
    mb.box("precast", RAMP_W[0] - 0.24, RAMP_W[1] + 0.24, RAMP_W[2] - 0.26, RAMP_W[2] - 0.015, ROOF_Z + 0.018, ROOF_Z + 1.25)
    mb.box("precast", RAMP_E[0] - 0.24, RAMP_E[1] + 0.24, RAMP_E[3] + 0.015, RAMP_E[3] + 0.26, ROOF_Z + 0.018, ROOF_Z + 1.25)

    # 3) AUTOMATED VEHICULAR PORTALS — SOUTH ENTER (sv_08) & NORTH EXIT (sv_05/06) + FLUSH CONCRETE DRIVEWAY APRONS!
    # Flush L1 concrete driveway aprons bridging through South ENTER, North EXIT & East SE ENTER portals!
    mb.box("deck", 321.5, 334.8, Y0 - 0.50, Y0 + 0.485, -0.14, 0.00)
    mb.box("deck", 332.6, 344.8, Y1 - 0.485, Y1 + 0.50, -0.14, 0.00)
    mb.box("deck", X1 - 0.485, X1 + 0.50, -282.1, -273.8, -0.14, 0.00)

    def add_gate_portal(cx_p, y_p, dir_in=1.0):
        # Concrete center island + 2 automated Purdue Gold ticket/payment kiosks (w/ backlit screens!) + 8 yellow bollards + 2 striped barrier gate arms + 2-sided clearance bar!
        mb.box("col_conc", cx_p - 0.65, cx_p + 0.65, y_p - 2.2, y_p + 2.2, 0.012, 0.18)
        for dx_k in (-0.32, 0.32):
            kx = cx_p + dx_k
            mb.box("gold", kx - 0.22, kx + 0.22, y_p - 0.35, y_p + 0.35, 0.19, 1.38)
            mb.box("steel_dark", kx - 0.24, kx + 0.24, y_p - 0.38, y_p + 0.38, 1.39, 1.48)
            # Dark bezel + backlit touch screen + card/ticket slot on driver side of each automated kiosk (strictly 10mm clear -> ZERO SAT!)
            sx_face = (kx - 0.244) if dx_k < 0 else (kx + 0.230)
            mb.box("steel_dark", sx_face, sx_face + 0.014, y_p - 0.22, y_p + 0.22, 0.86, 1.28)
            sx_scr = (kx - 0.262) if dx_k < 0 else (kx + 0.254)
            mb.box("led_strip", sx_scr, sx_scr + 0.008, y_p - 0.15, y_p + 0.15, 0.98, 1.20)
            # Front/back status strip on kiosks facing approaching drivers (strictly 10mm clear!)
            ky_f = y_p - dir_in * 0.372
            mb.box("steel_dark", kx - 0.16, kx + 0.16, ky_f - 0.008, ky_f + 0.008, 0.90, 1.24)
            ky_s = y_p - dir_in * 0.394
            mb.box("led_strip",  kx - 0.12, kx + 0.12, ky_s - 0.004, ky_s + 0.004, 1.00, 1.18)
        for dx_b in (-3.6, -0.55, 0.55, 3.6):
            for dy_b in (-1.8, 1.8):
                bz0 = 0.195 if abs(dx_b) < 1.0 else 0.020
                mb.cyl_z("safety_yel", cx_p + dx_b, y_p + dy_b, 0.09, bz0, 1.05, segs=10)
        # Barrier gate pedestals + striped red/white horizontal gate arms (works identically for dir_in = +1 AND -1!)
        gy_arm = y_p + dir_in * 0.90
        for side_s in (-1.0, 1.0):
            gx = cx_p + side_s * 0.45
            mb.box("safety_yel", gx - 0.20, gx + 0.20, gy_arm - 0.20, gy_arm + 0.20, 0.19, 1.08)
            for seg_g in range(6):
                gm = "safety_red" if (seg_g % 2 == 0) else "stripe_w"
                ga = gx + side_s * (0.22 + seg_g * 0.48)
                gb = gx + side_s * (0.22 + (seg_g + 1) * 0.48 - 0.010)
                mb.box(gm, min(ga, gb), max(ga, gb), gy_arm - 0.04, gy_arm + 0.04, 0.88, 0.96)
        # Overhead hanging 2-sided "MAX CLEARANCE 7'-6"" bar cleanly suspended at z = 2.28m!
        bar_y = y_p - dir_in * 1.4
        mb.box("safety_yel", cx_p - 4.4, cx_p + 4.4, bar_y - 0.08, bar_y + 0.08, 2.26, 2.54)
        mb.cyl_z("steel_dark", cx_p - 3.6, bar_y, 0.018, 2.55, 3.28, segs=6)
        mb.cyl_z("steel_dark", cx_p + 3.6, bar_y, 0.018, 2.55, 3.28, segs=6)
        for face_s in (-1.0, 1.0):
            fy = bar_y + face_s * 0.092
            p_l, p_r = (cx_p - 4.3, cx_p + 4.3) if face_s < 0 else (cx_p + 4.3, cx_p - 4.3)
            mb.quad("sign_clearance", [(p_l, fy, 2.28), (p_r, fy, 2.28), (p_r, fy, 2.52), (p_l, fy, 2.52)], uv_rect=True)

    # South main ENTER portal centered in Bay 2 (x = 306.5 + 1.5*14.425 = 328.14, y = Y0 - 0.4)
    add_gate_portal(328.14, Y0 + 1.2, dir_in=1.0)
    # North main EXIT portal centered in Bay 3 (x = 306.12 + 2.5*13.02 = 338.67, y = Y1 - 1.2)
    add_gate_portal(338.67, Y1 - 1.2, dir_in=-1.0)

    # Helper: solid 3D sloped tubular stainless rail along Y (zero paper-thin edges!)
    def add_sloped_rail(mat_key, xc, y0, z0, y1, z1, hw=0.028, hh=0.024):
        bm_r = mb._bm(mat_key)
        p0 = [bm_r.verts.new(Vector((xc - hw, y0, z0 - hh))), bm_r.verts.new(Vector((xc + hw, y0, z0 - hh))),
              bm_r.verts.new(Vector((xc + hw, y0, z0 + hh))), bm_r.verts.new(Vector((xc - hw, y0, z0 + hh)))]
        p1 = [bm_r.verts.new(Vector((xc - hw, y1, z1 - hh))), bm_r.verts.new(Vector((xc + hw, y1, z1 - hh))),
              bm_r.verts.new(Vector((xc + hw, y1, z1 + hh))), bm_r.verts.new(Vector((xc - hw, y1, z1 + hh)))]
        bm_r.faces.new(list(reversed(p0))); bm_r.faces.new(p1)
        for k in range(4):
            kn = (k + 1) % 4
            bm_r.faces.new([p0[k], p0[kn], p1[kn], p1[k]])

    # 4) SW & NW 5-LEVEL GLAZED TERRAZZO ELEVATOR LOBBIES + CODE-COMPLIANT SWITCHBACK STAIRWELLS!
    def add_elevator_stair_core(corner="SW"):
        is_sw = (corner == "SW")
        xa, xb = (300.05, 306.42) if is_sw else (300.05, 306.05)
        ya, yb = (-289.15, -282.85) if is_sw else (-200.55, -193.75)
        # Chamfered outer lobby bay corner matching SW/NW 45° curtain wall (strictly 0.35m clear of glass -> ZERO blocked glazing!)
        if is_sw:
            ch_poly = [(300.04, -289.15), (300.04, -287.20), (298.35, -287.20), (302.30, -291.15), (302.30, -289.15)]
        else:
            ch_poly = [(300.04, -193.75), (301.95, -193.75), (301.95, -192.15), (298.00, -196.10), (300.04, -196.10)]
        # Elevator shaft bank sits on inner side; glazed terrazzo lobby opens toward chamfered glass curtain wall!
        for lv_idx, z_lv in enumerate(LEVEL_Z):
            # Polished terrazzo elevator lobby slab (strictly disjoint from concrete deck -> ZERO SAT coplanar!)
            z_bot_l = -0.14 if lv_idx == 0 else (z_lv - SLAB_T)
            mb.box("terrazzo", xa, xb, ya, yb, z_bot_l, z_lv + 0.016)
            # Chamfered terrazzo landing extension filling the diagonal glazed atrium bay cleanly!
            mb.poly_flat("terrazzo", ch_poly, z_lv + 0.016, flip=not is_sw)
            mb.poly_flat("plaster",  ch_poly, z_bot_l + 0.01, flip=is_sw)
            # Ceiling plaster soffit & recessed warm lobby LED downlights (strictly 12mm clear -> ZERO SAT!)
            z_top_l = (LEVEL_Z[lv_idx + 1] - SLAB_T - 0.02) if lv_idx < 4 else (TOWER_W_H - 1.10)
            mb.box("plaster", xa + 0.05, xb - 0.05, ya + 0.05, yb - 0.05, z_top_l, z_top_l + 0.06)
            for lx_d in (xa + 1.8, xa + 4.4):
                mb.cyl_z("led_strip", lx_d, 0.5 * (ya + yb), 0.24, z_top_l - 0.055, z_top_l - 0.012, segs=12)
            # Twin brushed-stainless passenger elevator doors along East wall of lobby (strictly clear of outer brick shaft wall!)
            ex_d = xb - 0.68
            mb.box("plaster", ex_d, xb - 0.52, ya + 0.15, yb - 0.15, z_lv + 0.028, z_top_l - 0.015)
            for ky_e in (-1.45, 1.45):
                ey_c = 0.5 * (ya + yb) + ky_e
                # Dark-bronze elevator doorframe + twin recessed brushed-stainless door leaves + glowing hall lantern!
                mb.box("frame", ex_d - 0.05, ex_d - 0.01, ey_c - 0.68, ey_c + 0.68, z_lv + 0.028, z_lv + 2.28)
                mb.box("stainless", ex_d - 0.080, ex_d - 0.062, ey_c - 0.58, ey_c - 0.015, z_lv + 0.036, z_lv + 2.18)
                mb.box("stainless", ex_d - 0.080, ex_d - 0.062, ey_c + 0.015, ey_c + 0.58, z_lv + 0.036, z_lv + 2.18)
                mb.box("led_warm",  ex_d - 0.075, ex_d - 0.055, ey_c - 0.18, ey_c + 0.18, z_lv + 2.34, z_lv + 2.48)
            # Call button panel & packed PGG Elevator Lobby Directory Plaque between twin elevators!
            ym_e = 0.5 * (ya + yb)
            mb.box("stainless", ex_d - 0.065, ex_d - 0.04, ym_e - 0.10, ym_e + 0.10, z_lv + 1.02, z_lv + 1.32)
            mb.quad("sign_elev_dir", [(ex_d - 0.072, ym_e + 0.52, z_lv + 1.42), (ex_d - 0.072, ym_e - 0.52, z_lv + 1.42),
                                      (ex_d - 0.072, ym_e - 0.52, z_lv + 2.08), (ex_d - 0.072, ym_e + 0.52, z_lv + 2.08)], uv_rect=True)
            # Illuminated green EXIT sign above lobby-to-garage portal
            y_ex = yb - 0.12 if is_sw else ya + 0.12
            mb.box("exit_grn", xa + 2.2, xa + 2.75, y_ex - 0.06, y_ex + 0.06, z_lv + 2.48, z_lv + 2.70)

        # Adjoining Code-Compliant Multi-Level Switchback Concrete Stairwell (strictly clear of brick return walls!)
        sx0, sx1 = (297.6, 300.0) if is_sw else (297.2, 299.9)
        sy0, sy1 = (-286.75, -283.48) if is_sw else (-199.90, -196.65)
        for lv_idx in range(4):
            za, zb = LEVEL_Z[lv_idx], LEVEL_Z[lv_idx + 1]
            zm = 0.5 * (za + zb)
            # Mid-landing slab at North/South half of shaft
            mb.box("col_conc", sx0, sx1, sy1 - 1.15, sy1, zm - 0.18, zm)
            # Flight 1 (lower half -> mid-landing, 8mm control joint clear of mid-landing -> ZERO SAT!)
            n_st = 9
            fx0, fx1 = sx0 + 0.10, 0.5 * (sx0 + sx1) - 0.06
            fy0, fy1 = sy0 + 0.10, sy1 - 1.158
            bm_s = mb._bm("col_conc")
            prof = []
            dy_s = (fy1 - fy0) / n_st
            dz_s = (zm - za) / n_st
            for k in range(n_st):
                prof.append((fy0 + k * dy_s, za + k * dz_s))
                prof.append((fy0 + k * dy_s, za + (k + 1) * dz_s))
            prof += [(fy1, zm), (fy1, zm - 0.22), (fy0, za - 0.10)]
            va = [bm_s.verts.new(Vector((fx0, py, pz))) for (py, pz) in prof]
            vb = [bm_s.verts.new(Vector((fx1, py, pz))) for (py, pz) in prof]
            bm_s.faces.new(list(reversed(va))); bm_s.faces.new(vb)
            for k in range(len(prof)):
                kn = (k + 1) % len(prof)
                bm_s.faces.new([va[k], va[kn], vb[kn], vb[k]])
            for k in range(n_st):
                py = fy0 + k * dy_s; pz = za + (k + 1) * dz_s
                mb.box("nosing", fx0 + 0.03, fx1 - 0.03, py + 0.012, py + 0.065, pz + 0.008, pz + 0.020)
            # Solid 3D brushed-stainless top handrail + sloped bottom shoe rail + dense vertical steel balusters (<= 0.11 m)!
            rx = fx1 - 0.04
            add_sloped_rail("stainless", rx, fy0, za + 0.99, fy1, zm + 0.99, hw=0.028, hh=0.026)
            add_sloped_rail("steel_dark", rx, fy0, za + 0.12, fy1, zm + 0.12, hw=0.018, hh=0.018)
            for kb in range(18):
                fb = kb / 17.0
                mb.cyl_z("steel_dark", rx, fy0 + fb * (fy1 - fy0), 0.011, za + fb * (zm - za) + 0.14, za + fb * (zm - za) + 0.96, segs=6)

            # Flight 2 (mid-landing -> upper deck, smooth sloped waist soffit + 9 steps + dense balusters!)
            gx0, gx1 = 0.5 * (sx0 + sx1) + 0.06, sx1 - 0.10
            prof2 = []
            dz2 = (zb - zm) / n_st
            for k in range(n_st):
                prof2.append((fy1 - k * dy_s, zm + k * dz2))
                prof2.append((fy1 - k * dy_s, zm + (k + 1) * dz2))
            prof2 += [(fy0, zb), (fy0, zb - 0.22), (fy1, zm - 0.14)]
            va2 = [bm_s.verts.new(Vector((gx0, py, pz))) for (py, pz) in prof2]
            vb2 = [bm_s.verts.new(Vector((gx1, py, pz))) for (py, pz) in prof2]
            bm_s.faces.new(va2); bm_s.faces.new(list(reversed(vb2)))
            for k in range(len(prof2)):
                kn = (k + 1) % len(prof2)
                bm_s.faces.new([va2[k], va2[kn], vb2[kn], vb2[k]])
            for k in range(n_st):
                py = fy1 - k * dy_s; pz = zm + (k + 1) * dz2
                mb.box("nosing", gx0 + 0.03, gx1 - 0.03, py - 0.065, py - 0.012, pz + 0.008, pz + 0.020)
            rx2 = gx0 + 0.04
            add_sloped_rail("stainless", rx2, fy1, zm + 0.99, fy0, zb + 0.99, hw=0.028, hh=0.026)
            add_sloped_rail("steel_dark", rx2, fy1, zm + 0.12, fy0, zb + 0.12, hw=0.018, hh=0.018)
            for kb in range(18):
                fb = kb / 17.0
                mb.cyl_z("steel_dark", rx2, fy1 - fb * (fy1 - fy0), 0.011, zm + fb * (zb - zm) + 0.14, zm + fb * (zb - zm) + 0.96, segs=6)
            # Outer wall-mounted solid 3D stainless steel handrails along both flights!
            add_sloped_rail("stainless", fx0 + 0.055, fy0, za + 0.95, fy1, zm + 0.95, hw=0.024, hh=0.022)
            add_sloped_rail("stainless", gx1 - 0.055, fy1, zm + 0.95, fy0, zb + 0.95, hw=0.024, hh=0.022)
            # Mid-landing center well safety guardrail joining Flight 1 & Flight 2 handrails
            mb.box("stainless", rx - 0.028, rx2 + 0.028, fy1 - 0.028, fy1 + 0.028, zm + 0.965, zm + 1.018)
            # Topmost-floor safety guardrail across open stairwell drop-off (keeps intermediate flights 100% walkable!)
            if lv_idx == 3:
                mb.box("stainless", fx0, fx1, fy0 - 0.03, fy0 + 0.03, zb + 1.02, zb + 1.07)
                for kp in range(10):
                    px_g = fx0 + (fx1 - fx0) * kp / 9.0
                    mb.cyl_z("steel_dark", px_g, fy0, 0.011, zb + 0.015, zb + 1.02, segs=6)

    def add_se_stair_core():
        """Code-compliant 5-level switchback concrete stairwell inside SE 45°-chamfered glazed tower (visible through glass!)."""
        sx0, sx1 = 365.10, 368.30
        sy0, sy1 = -288.10, -284.10
        for lv_idx in range(4):
            za, zb = LEVEL_Z[lv_idx], LEVEL_Z[lv_idx + 1]
            zm = 0.5 * (za + zb)
            mb.box("col_conc", sx0, sx1, sy1 - 1.25, sy1, zm - 0.18, zm)
            n_st = 9
            fx0, fx1 = sx0 + 0.12, 0.5 * (sx0 + sx1) - 0.08
            gx0, gx1 = 0.5 * (sx0 + sx1) + 0.08, sx1 - 0.12
            fy0, fy1 = sy0 + 0.12, sy1 - 1.258
            bm_s = mb._bm("col_conc")
            dy_s = (fy1 - fy0) / n_st
            dz1 = (zm - za) / n_st
            dz2 = (zb - zm) / n_st
            # Flight 1
            prof = []
            for k in range(n_st):
                prof.append((fy0 + k * dy_s, za + k * dz1))
                prof.append((fy0 + k * dy_s, za + (k + 1) * dz1))
            prof += [(fy1, zm), (fy1, zm - 0.22), (fy0, za - 0.10)]
            va = [bm_s.verts.new(Vector((fx0, py, pz))) for (py, pz) in prof]
            vb = [bm_s.verts.new(Vector((fx1, py, pz))) for (py, pz) in prof]
            bm_s.faces.new(list(reversed(va))); bm_s.faces.new(vb)
            for k in range(len(prof)):
                kn = (k + 1) % len(prof)
                bm_s.faces.new([va[k], va[kn], vb[kn], vb[k]])
            for k in range(n_st):
                py = fy0 + k * dy_s; pz = za + (k + 1) * dz1
                mb.box("nosing", fx0 + 0.03, fx1 - 0.03, py + 0.012, py + 0.065, pz + 0.008, pz + 0.020)
            rx = fx1 - 0.04
            add_sloped_rail("stainless", rx, fy0, za + 0.99, fy1, zm + 0.99, hw=0.028, hh=0.026)
            add_sloped_rail("steel_dark", rx, fy0, za + 0.12, fy1, zm + 0.12, hw=0.018, hh=0.018)
            for kb in range(20):
                fb = kb / 19.0
                mb.cyl_z("steel_dark", rx, fy0 + fb * (fy1 - fy0), 0.011, za + fb * (zm - za) + 0.14, za + fb * (zm - za) + 0.96, segs=6)
            # Flight 2
            prof2 = []
            for k in range(n_st):
                prof2.append((fy1 - k * dy_s, zm + k * dz2))
                prof2.append((fy1 - k * dy_s, zm + (k + 1) * dz2))
            prof2 += [(fy0, zb), (fy0, zb - 0.22), (fy1, zm - 0.14)]
            va2 = [bm_s.verts.new(Vector((gx0, py, pz))) for (py, pz) in prof2]
            vb2 = [bm_s.verts.new(Vector((gx1, py, pz))) for (py, pz) in prof2]
            bm_s.faces.new(va2); bm_s.faces.new(list(reversed(vb2)))
            for k in range(len(prof2)):
                kn = (k + 1) % len(prof2)
                bm_s.faces.new([va2[k], va2[kn], vb2[kn], vb2[k]])
            for k in range(n_st):
                py = fy1 - k * dy_s; pz = zm + (k + 1) * dz2
                mb.box("nosing", gx0 + 0.03, gx1 - 0.03, py - 0.065, py - 0.012, pz + 0.008, pz + 0.020)
            rx2 = gx0 + 0.04
            add_sloped_rail("stainless", rx2, fy1, zm + 0.99, fy0, zb + 0.99, hw=0.028, hh=0.026)
            add_sloped_rail("steel_dark", rx2, fy1, zm + 0.12, fy0, zb + 0.12, hw=0.018, hh=0.018)
            for kb in range(20):
                fb = kb / 19.0
                mb.cyl_z("steel_dark", rx2, fy1 - fb * (fy1 - fy0), 0.011, zm + fb * (zb - zm) + 0.14, zm + fb * (zb - zm) + 0.96, segs=6)
            add_sloped_rail("stainless", fx0 + 0.055, fy0, za + 0.95, fy1, zm + 0.95, hw=0.024, hh=0.022)
            add_sloped_rail("stainless", gx1 - 0.055, fy1, zm + 0.95, fy0, zb + 0.95, hw=0.024, hh=0.022)
            mb.box("stainless", rx - 0.028, rx2 + 0.028, fy1 - 0.028, fy1 + 0.028, zm + 0.965, zm + 1.018)
            if lv_idx == 3:
                mb.box("stainless", fx0, fx1, fy0 - 0.03, fy0 + 0.03, zb + 1.02, zb + 1.07)
                for kp in range(10):
                    px_g = fx0 + (fx1 - fx0) * kp / 9.0
                    mb.cyl_z("steel_dark", px_g, fy0, 0.011, zb + 0.015, zb + 1.02, segs=6)

    add_elevator_stair_core("SW")
    add_elevator_stair_core("NW")
    add_se_stair_core()

    # 5) 100% NATIVE ARCHITECTURAL LIGHTING (ALL INVISIBLE TO CAMERA / GLOSSY / TRANSMISSION!)
    lights = []
    # Covered decks L1..L4: 4 x 4 grid of bright balanced garage LED area lights per deck (64 lights!)
    for lv_idx in range(4):
        z_l = LEVEL_Z[lv_idx + 1] - SLAB_T - 0.24
        for ix, lx in enumerate((309.5, 323.5, 346.0, 360.0)):
            for iy, ly in enumerate((-276.0, -254.0, -230.0, -206.0)):
                lights.append((f"PGG_Light_L{lv_idx+1}_{ix}_{iy}", lx, ly, z_l, 8.0, 14.0, 680.0, (1.0, 0.96, 0.90)))
    # Ramp corridor illumination along both central ramps (L1..L4)
    for lv_idx in range(4):
        zm = 0.5 * (LEVEL_Z[lv_idx] + LEVEL_Z[lv_idx + 1]) + 2.15
        lights.append((f"PGG_Light_RampW_L{lv_idx+1}", 329.3, -234.0, zm, 6.0, 22.0, 820.0, (1.0, 0.96, 0.90)))
        lights.append((f"PGG_Light_RampE_L{lv_idx+1}", 340.2, -249.0, zm, 6.0, 22.0, 820.0, (1.0, 0.96, 0.90)))
    # SW & NW Elevator Lobbies + Stairwells on EVERY level (L1..L5) — ZERO pitch-black stairwell shafts!
    for lv_idx, z_lv in enumerate(LEVEL_Z):
        zl = z_lv + 2.85
        lights.append((f"PGG_Light_SW_Lobby_L{lv_idx+1}", 303.2, -286.0, zl, 4.8, 4.8, 360.0, (1.0, 0.95, 0.88)))
        lights.append((f"PGG_Light_NW_Lobby_L{lv_idx+1}", 303.0, -197.2, zl, 4.8, 4.8, 360.0, (1.0, 0.95, 0.88)))
        lights.append((f"PGG_Light_SW_Stair_L{lv_idx+1}", 298.8, -284.8, zl, 2.0, 2.8, 220.0, (1.0, 0.96, 0.90)))
        lights.append((f"PGG_Light_NW_Stair_L{lv_idx+1}", 298.5, -198.6, zl, 2.0, 2.8, 220.0, (1.0, 0.96, 0.90)))
        lights.append((f"PGG_Light_SE_Stair_L{lv_idx+1}", 366.7, -286.1, zl, 2.6, 3.0, 240.0, (1.0, 0.96, 0.90)))
    # South ENTER & North EXIT vehicular portal soffit illumination
    lights.append(("PGG_Light_South_Portal", 328.14, Y0 + 1.5, 2.95, 10.0, 5.0, 620.0, (1.0, 0.96, 0.90)))
    lights.append(("PGG_Light_North_Portal", 338.67, Y1 - 1.5, 2.95, 10.0, 5.0, 620.0, (1.0, 0.96, 0.90)))

    for (nm, lx, ly, lz, sx, sy, en, col) in lights:
        add_native_area_light(coll, root, nm, lx, ly, lz, sx, sy, en, col)

    mb.finalize()


# ---------------------------------------------------------------------------
# 9. SCENE ASSEMBLY & SAVE
# ---------------------------------------------------------------------------
def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.name = SCENE_NAME
    scene.unit_settings.system = 'METRIC'
    scene.unit_settings.scale_length = 1.0

    coll = bpy.data.collections.new(COLL_NAME)
    scene.collection.children.link(coll)
    root = bpy.data.objects.new(ROOT_NAME, None)
    root.empty_display_type = 'PLAIN_AXES'
    root.empty_display_size = 2.0
    root.location = (0.0, 0.0, 0.0)
    coll.objects.link(root)

    build_materials()
    build_exterior(coll, root)
    build_interior(coll, root)

    bpy.ops.file.pack_all()
    os.makedirs(os.path.dirname(OUT_BLEND), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND)

    objs = list(coll.all_objects)
    meshes = [o for o in objs if o.type == 'MESH']
    lits = [o for o in objs if o.type == 'LIGHT']
    verts = sum(len(o.data.vertices) for o in meshes)
    polys = sum(len(o.data.polygons) for o in meshes)
    mn = Vector((1e9, 1e9, 1e9)); mx = Vector((-1e9, -1e9, -1e9))
    dg = bpy.context.evaluated_depsgraph_get()
    for o in meshes:
        oe = o.evaluated_get(dg)
        for c in oe.bound_box:
            wc = oe.matrix_world @ Vector(c)
            mn = Vector((min(mn.x, wc.x), min(mn.y, wc.y), min(mn.z, wc.z)))
            mx = Vector((max(mx.x, wc.x), max(mx.y, wc.y), max(mx.z, wc.z)))
    print(f"SAVED: {OUT_BLEND}")
    print(f"Collection: {COLL_NAME} | Root: {ROOT_NAME} | Objects: {len(objs)} ({len(meshes)} meshes, {len(lits)} native lights)")
    print(f"Verts: {verts:,} | Polys: {polys:,}")
    print(f"Bounds min: {[round(x,3) for x in mn]} | max: {[round(x,3) for x in mx]}")
    print(f"Size: {[round(mx[i]-mn[i],3) for i in range(3)]}")


if __name__ == "__main__":
    main()
