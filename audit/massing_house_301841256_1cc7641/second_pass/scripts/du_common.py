import os, math, bpy, bmesh
from mathutils import Vector

BID = "massing_house_301841256_1cc7641"
ROOT_WIN = r"C:\Users\Tobin\Documents\Blender\PurdueMap"
TEX_DIR = os.path.join(ROOT_WIN, "audit", BID, "second_pass", "textures")

# Authoritative 9-vertex CCW Purdue GIS FID 751 footprint in LOCAL coordinates (kind=detailed, origin [-1057.421769, 496.563548])
FID751_VERTS = [
    (-24.2932,  -0.8253),  # V0: West-North corner
    (-20.2407, -11.3049),  # V1: West-South corner
    (  1.9541,  -2.2577),  # V2: Entry Pavilion NW inner corner
    (  2.6363,  -5.9539),  # V3: Entry Pavilion SW front corner
    (  6.6122,  -5.4854),  # V4: Entry Pavilion SE front corner
    (  5.8970,  -1.5432),  # V5: Entry Pavilion NE inner corner
    ( 19.5011,  -8.0870),  # V6: East-South corner
    ( 24.0558,   2.3694),  # V7: East-North corner
    (  5.0596,  10.6197),  # V8: North Apex corner
]

# Calibrated 2018 3DEP LiDAR NDHM & GSV elevation datums (m):
Z_PLINTH = 0.92
Z_F1 = 3.45       # F1 ceiling; F2 floor = 3.58
Z_F2 = 6.55       # F2 ceiling; F3 floor = 6.68
Z_EAVE = 9.65     # Main 3-story eave (LiDAR p10=8.88..9.65)
Z_RIDGE = 13.05   # Main boomerang ridge & front/rear cross-gable peak (LiDAR p90=12.98, p95=13.12!)
Z_CHIM = 14.55    # Twin West & East end-wall brick chimneys (LiDAR max=14.95!)
Z_PORCH_EAVE = 4.68
Z_PORCH_PEAK = 6.88
T_WALL = 0.34

def _unit(dx, dy):
    L = math.hypot(dx, dy)
    return (dx / L, dy / L)

class Frame2D:
    """2D wing coordinate frame: (s along wall, d inward perpendicular, z elevation) -> local (X, Y, Z)."""
    def __init__(self, orig, p_end):
        self.ox, self.oy = orig
        dx, dy = p_end[0] - orig[0], p_end[1] - orig[1]
        self.L = math.hypot(dx, dy)
        self.ux, self.uy = dx / self.L, dy / self.L
        # Leftward normal (inward for CCW polygon edges!)
        self.vx, self.vy = -self.uy, self.ux

    def pt(self, s, d, z=0.0):
        return (self.ox + s * self.ux + d * self.vx, self.oy + s * self.uy + d * self.vy, z)

    def xy(self, s, d):
        return (self.ox + s * self.ux + d * self.vx, self.oy + s * self.uy + d * self.vy)

    def yaw_deg(self):
        return math.degrees(math.atan2(self.uy, self.ux))

# Primary architectural wing frames
FW_S = Frame2D(FID751_VERTS[1], FID751_VERTS[2])  # West Wing South front (L=23.968m, +22.18deg)
FW_N = Frame2D(FID751_VERTS[8], FID751_VERTS[0])  # West Wing North rear (L=31.505m, -158.70deg)
FW_W = Frame2D(FID751_VERTS[0], FID751_VERTS[1])  # West Gable Chimney End (L=11.236m)
FE_S = Frame2D(FID751_VERTS[5], FID751_VERTS[6])  # East Wing South front (L=15.096m, -25.69deg)
FE_N = Frame2D(FID751_VERTS[7], FID751_VERTS[8])  # East Wing North rear (L=20.711m, +156.52deg)
FE_E = Frame2D(FID751_VERTS[6], FID751_VERTS[7])  # East Gable Chimney End (L=11.405m)
FP_S = Frame2D(FID751_VERTS[3], FID751_VERTS[4])  # South Entry Pavilion front (L=4.004m, +6.72deg)
FP_W = Frame2D(FID751_VERTS[2], FID751_VERTS[3])  # Entry Pavilion West side (L=3.758m)
FP_E = Frame2D(FID751_VERTS[4], FID751_VERTS[5])  # Entry Pavilion East side (L=4.007m)

def offset_poly_inward(pts, dist):
    """Mitered inward offset of CCW 2D polygon by `dist` meters."""
    n = len(pts); out = []
    for i in range(n):
        p0, p1, p2 = pts[(i - 1) % n], pts[i], pts[(i + 1) % n]
        u1 = _unit(p1[0] - p0[0], p1[1] - p0[1])
        u2 = _unit(p2[0] - p1[0], p2[1] - p1[1])
        n1 = (-u1[1], u1[0]); n2 = (-u2[1], u2[0])
        bx, by = n1[0] + n2[0], n1[1] + n2[1]
        bl = math.hypot(bx, by)
        if bl < 1e-5:
            out.append((p1[0] + n1[0] * dist, p1[1] + n1[1] * dist))
        else:
            bx /= bl; by /= bl
            dot = max(0.35, bx * n1[0] + by * n1[1])
            sc = dist / dot
            out.append((p1[0] + bx * sc, p1[1] + by * sc))
    return out

INNER_VERTS = offset_poly_inward(FID751_VERTS, T_WALL)
UPPER_VERTS = [FID751_VERTS[0], FID751_VERTS[1], FID751_VERTS[2], FID751_VERTS[5], FID751_VERTS[6], FID751_VERTS[7], FID751_VERTS[8]]
UPPER_INNER = offset_poly_inward(UPPER_VERTS, T_WALL)
FC_S = Frame2D(FID751_VERTS[2], FID751_VERTS[5])  # Upper 2F/3F central connector across back of entry porch (L=4.007m)

def make_full_slab_poly():
    """Exact 9-vertex CCW slab flush (0.005m) along EVERY exterior wall (FW_S & FE_S 100% parallel -> ZERO floor/ceiling gaps!) while stepping cleanly behind FP_W/FP_E at V2/V5."""
    ui = list(offset_poly_inward(UPPER_INNER, 0.005))  # [U0(V0), U1(V1), U2(V2), U3(V5), U4(V6), U5(V7), U6(V8)]
    p_w2 = FW_S.xy(FW_S.L - 0.36, 0.346)
    p_c2 = (ui[2][0] + FC_S.vx * 0.34, ui[2][1] + FC_S.vy * 0.34)
    p_c3 = (ui[3][0] + FC_S.vx * 0.34, ui[3][1] + FC_S.vy * 0.34)
    p_e5 = FE_S.xy(0.45, 0.346)
    return [ui[0], ui[1], p_w2, p_c2, p_c3, p_e5, ui[4], ui[5], ui[6]]

def make_stair_notched_slab():
    """Exact 13-vertex CCW slab flush along EVERY wall with North-Central stairwell cleanly notched out (0 SAT!)."""
    base = make_full_slab_poly()
    p_ne = FW_S.xy(28.85, 10.22)
    p_se = FW_S.xy(28.85, 6.80)
    p_sw = FW_S.xy(24.56, 6.80)
    p_nw = FW_S.xy(24.56, 10.32)
    return base + [p_ne, p_se, p_sw, p_nw]

FULL_SLAB_POLY = make_full_slab_poly()
STAIR_SLAB_POLY = make_stair_notched_slab()

def _pbr(name, rgb, rough=0.5, metal=0.0, coat=0.0, spec=0.4, emit=None, emit_str=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    bsdf = m.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (*rgb, 1.0)
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metal
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = spec
    if coat > 0 and "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = coat
    if emit and emit_str > 0:
        bsdf.inputs["Emission Color"].default_value = (*emit, 1.0)
        bsdf.inputs["Emission Strength"].default_value = emit_str
    return m

def _tex_mat(name, fname, scale=0.5, rough=0.55, bump=0.10, spec=0.35, use_uv=False, use_alpha=False, emit_str=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; nodes = nt.nodes; links = nt.links
    bsdf = nodes["Principled BSDF"]
    bsdf.inputs["Roughness"].default_value = rough
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = spec
    tex = nodes.new("ShaderNodeTexImage")
    img = bpy.data.images.load(os.path.join(TEX_DIR, fname), check_existing=True)
    img.pack(); tex.image = img
    if use_uv:
        tc = nodes.new("ShaderNodeTexCoord"); links.new(tc.outputs["UV"], tex.inputs["Vector"])
    else:
        tex.projection = "BOX"; tex.projection_blend = 0.08
        tc = nodes.new("ShaderNodeTexCoord"); mp = nodes.new("ShaderNodeMapping")
        mp.inputs["Scale"].default_value = (scale, scale, scale)
        links.new(tc.outputs["Object"], mp.inputs["Vector"]); links.new(mp.outputs["Vector"], tex.inputs["Vector"])
    links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    if use_alpha:
        links.new(tex.outputs["Alpha"], bsdf.inputs["Alpha"])
    if emit_str > 0:
        links.new(tex.outputs["Color"], bsdf.inputs["Emission Color"])
        bsdf.inputs["Emission Strength"].default_value = emit_str
    if bump > 0:
        bmp = nodes.new("ShaderNodeBump"); bmp.inputs["Strength"].default_value = bump; bmp.inputs["Distance"].default_value = 0.015
        links.new(tex.outputs["Color"], bmp.inputs["Height"]); links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    return m

def _glass_clear():
    m = bpy.data.materials.new("DU_Glass_Clear"); m.use_nodes = True
    nt = m.node_tree; nodes = nt.nodes; links = nt.links; nodes.clear()
    out = nodes.new("ShaderNodeOutputMaterial"); mix = nodes.new("ShaderNodeMixShader")
    geo = nodes.new("ShaderNodeNewGeometry"); tr = nodes.new("ShaderNodeBsdfTransparent")
    gl = nodes.new("ShaderNodeBsdfGlass"); gl.inputs["Color"].default_value = (0.78, 0.87, 0.96, 1.0)
    gl.inputs["Roughness"].default_value = 0.03; gl.inputs["IOR"].default_value = 1.48
    mix2 = nodes.new("ShaderNodeMixShader"); mix2.inputs["Fac"].default_value = 0.62
    links.new(gl.outputs["BSDF"], mix2.inputs[1]); links.new(tr.outputs["BSDF"], mix2.inputs[2])
    links.new(geo.outputs["Backfacing"], mix.inputs["Fac"])
    links.new(mix2.outputs["Shader"], mix.inputs[1]); links.new(tr.outputs["BSDF"], mix.inputs[2])
    links.new(mix.outputs["Shader"], out.inputs["Surface"])
    return m

def _glass_frost():
    """Double-sided acid-etched frosted bathroom privacy glass (opaque privacy from BOTH inside & outside!)."""
    m = bpy.data.materials.new("DU_Glass_Frosted"); m.use_nodes = True
    nt = m.node_tree; nodes = nt.nodes; links = nt.links; nodes.clear()
    out = nodes.new("ShaderNodeOutputMaterial"); mix = nodes.new("ShaderNodeMixShader")
    mix.inputs["Fac"].default_value = 0.45
    bsdf = nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (0.86, 0.90, 0.94, 1.0); bsdf.inputs["Roughness"].default_value = 0.55
    tl = nodes.new("ShaderNodeBsdfTranslucent"); tl.inputs["Color"].default_value = (0.90, 0.93, 0.96, 1.0)
    links.new(bsdf.outputs["BSDF"], mix.inputs[1]); links.new(tl.outputs["BSDF"], mix.inputs[2])
    links.new(mix.outputs["Shader"], out.inputs["Surface"])
    return m

def build_materials():
    return {
        # Exterior architecture (calibrated 1:1 to gsv_01..05!)
        "brick_red":   _tex_mat("DU_Brick_Red", "du_brick_red.png", scale=0.45, rough=0.78, bump=0.18, spec=0.22),
        "brick_buff":  _tex_mat("DU_Brick_Buff", "du_brick_buff.png", scale=0.45, rough=0.80, bump=0.14, spec=0.22),
        "plinth":      _tex_mat("DU_Split_Stone", "du_split_stone.png", scale=0.42, rough=0.84, bump=0.20, spec=0.20),
        "limestone":   _pbr("DU_Limestone", (0.64, 0.61, 0.54), rough=0.78, spec=0.22),
        "shingle":     _tex_mat("DU_Shingle_Roof", "du_shingle_roof.png", scale=0.45, rough=0.90, bump=0.20, spec=0.12),
        "burgundy":    _pbr("DU_Burgundy_Trim", (0.19, 0.026, 0.032), rough=0.46, spec=0.28),
        "du_blue":     _pbr("DU_Royal_Blue", (0.022, 0.105, 0.38), rough=0.38, spec=0.40),
        "du_blue_lt":  _pbr("DU_Bleacher_Blue", (0.028, 0.145, 0.48), rough=0.44, spec=0.35),
        "du_gold":     _pbr("DU_Old_Gold", (0.76, 0.56, 0.12), rough=0.32, metal=0.68),
        "white_trim":  _pbr("DU_White_Trim", (0.86, 0.85, 0.82), rough=0.44, spec=0.30),
        "concrete":    _pbr("DU_Concrete", (0.56, 0.55, 0.52), rough=0.88, spec=0.15),
        "asphalt":     _pbr("DU_Asphalt", (0.14, 0.14, 0.15), rough=0.90, spec=0.14),
        "sand":        _pbr("DU_Volleyball_Sand", (0.68, 0.58, 0.42), rough=0.95, spec=0.10),
        "mulch":       _pbr("DU_Mulch", (0.12, 0.08, 0.055), rough=0.95, spec=0.08),
        "iron":        _pbr("DU_Wrought_Iron", (0.05, 0.055, 0.06), rough=0.42, metal=0.88),
        "glass":       _glass_clear(),
        "glass_frost": _glass_frost(),
        # Interior architecture & finishes
        "plaster":     _pbr("DU_Int_Plaster", (0.88, 0.87, 0.84), rough=0.72, spec=0.20),
        "ceiling":     _pbr("DU_Int_Ceiling", (0.91, 0.90, 0.88), rough=0.78, spec=0.15),
        "navy_wall":   _pbr("DU_Navy_Accent", (0.06, 0.12, 0.26), rough=0.62, spec=0.22),
        "charcoal":    _pbr("DU_Charcoal_Trim", (0.16, 0.18, 0.21), rough=0.52),
        "oak_flr":     _tex_mat("DU_Oak_Floor", "du_oak_plank.png", scale=0.42, rough=0.38, bump=0.05),
        "walnut_flr":  _tex_mat("DU_Walnut_Floor", "du_walnut_plank.png", scale=0.42, rough=0.38, bump=0.05),
        "marble_flr":  _tex_mat("DU_Marble_Floor", "du_marble_floor.png", scale=0.50, rough=0.22, bump=0.03),
        "subway_tile": _tex_mat("DU_Subway_Tile", "du_subway_tile.png", scale=0.72, rough=0.18, bump=0.06),
        "quarry_tile": _tex_mat("DU_Quarry_Tile", "du_quarry_tile.png", scale=0.55, rough=0.52, bump=0.08),
        "bath_floor":  _tex_mat("DU_Bath_Floor", "du_bath_floor.png", scale=0.62, rough=0.32, bump=0.04),
        # Furniture, metals & botanicals
        "oak_trim":    _pbr("DU_Oak_Wood", (0.42, 0.27, 0.14), rough=0.42),
        "walnut":      _pbr("DU_Walnut_Wood", (0.19, 0.11, 0.06), rough=0.36),
        "oak_door":    _pbr("DU_Oak_Door", (0.28, 0.16, 0.08), rough=0.38),
        "leather":     _pbr("DU_Cognac_Leather", (0.35, 0.15, 0.07), rough=0.36, coat=0.25),
        "linen":       _pbr("DU_Linen", (0.88, 0.87, 0.84), rough=0.84),
        "rug_navy":    _pbr("DU_Rug_Navy", (0.08, 0.14, 0.28), rough=0.92),
        "rug_gold":    _pbr("DU_Rug_Gold", (0.34, 0.25, 0.10), rough=0.92),
        "porcelain":   _pbr("DU_Porcelain", (0.92, 0.92, 0.90), rough=0.10, coat=0.4),
        "stainless":   _pbr("DU_Stainless", (0.64, 0.67, 0.70), rough=0.22, metal=0.95),
        "chrome":      _pbr("DU_Chrome", (0.86, 0.88, 0.90), rough=0.08, metal=0.98),
        "brass":       _pbr("DU_Brass", (0.78, 0.58, 0.18), rough=0.22, metal=0.94),
        "mirror":      _pbr("DU_Mirror", (0.94, 0.96, 0.98), rough=0.015, metal=1.0),
        "black_mat":   _pbr("DU_Black_Mat", (0.04, 0.04, 0.05), rough=0.45),
        "billiard":    _pbr("DU_Billiard_Felt", (0.05, 0.26, 0.15), rough=0.88),
        "banker_grn":  _pbr("DU_Banker_Glass", (0.015, 0.18, 0.06), rough=0.12, coat=0.6, emit=(0.04, 0.28, 0.09), emit_str=0.45),
        "book_red":    _pbr("DU_Book_Red", (0.46, 0.08, 0.07), rough=0.68),
        "book_gold":   _pbr("DU_Book_Gold", (0.72, 0.54, 0.14), rough=0.62),
        "book_green":  _pbr("DU_Book_Green", (0.08, 0.28, 0.14), rough=0.68),
        "lamp_glow":   _pbr("DU_Lamp_Shade", (0.96, 0.91, 0.80), rough=0.45, emit=(1.0, 0.88, 0.66), emit_str=2.2),
        "fire_glow":   _pbr("DU_Fire_Ember", (0.95, 0.32, 0.04), rough=0.50, emit=(1.0, 0.28, 0.03), emit_str=4.5),
        "foliage_dk":  _pbr("DU_Foliage_Dark", (0.024, 0.072, 0.018), rough=0.80, spec=0.10),
        "foliage_mid": _pbr("DU_Foliage_Mid", (0.042, 0.108, 0.026), rough=0.76, spec=0.10),
        "foliage_lt":  _pbr("DU_Foliage_Light", (0.066, 0.148, 0.034), rough=0.74, spec=0.10),
        # UV-mapped TrueType signage & art
        "tex_monument": _tex_mat("DU_Tex_Monument", "du_monument_sign.png", rough=0.72, bump=0.04, use_uv=True),
        "tex_bl_txt":   _tex_mat("DU_Tex_Bleacher_Txt", "du_bleacher_text.png", rough=0.48, bump=0.0, use_uv=True),
        "tex_bl_crest": _tex_mat("DU_Tex_Bleacher_Crest", "du_bleacher_crest.png", rough=0.48, bump=0.0, use_uv=True),
        "tex_1300":     _tex_mat("DU_Tex_1300", "du_1300_plaque.png", rough=0.35, bump=0.0, use_uv=True),
        "tex_us_flag":  _tex_mat("DU_Tex_US_Flag", "du_us_flag.png", rough=0.80, bump=0.0, use_uv=True),
        "tex_du_flag":  _tex_mat("DU_Tex_DU_Flag", "du_frat_flag.png", rough=0.78, bump=0.0, use_uv=True),
        "tex_crest":    _tex_mat("DU_Tex_Crest", "du_coat_of_arms.png", rough=0.32, bump=0.0, use_uv=True),
        "tex_comp":     _tex_mat("DU_Tex_Composite", "du_composite_wall.png", rough=0.28, bump=0.0, use_uv=True),
        "tex_purdue":   _tex_mat("DU_Tex_Purdue", "du_purdue_art.png", rough=0.35, bump=0.0, use_uv=True),
        "tex_wb":       _tex_mat("DU_Tex_Whiteboard", "du_whiteboard.png", rough=0.20, bump=0.0, use_uv=True),
        "tex_sheet":    _tex_mat("DU_Tex_Sheet_Music", "du_sheet_music.png", rough=0.65, bump=0.0, use_uv=True),
        "tex_laptop":   _tex_mat("DU_Tex_Laptop_UI", "du_laptop_ui.png", rough=0.18, bump=0.0, use_uv=True, emit_str=0.55),
        "tex_tv":       _tex_mat("DU_Tex_TV_Mackey", "du_tv_mackey.png", rough=0.18, bump=0.0, use_uv=True, emit_str=0.75),
    }

class MeshBuilder:
    def __init__(self, name, mats):
        self.name = name; self.mats = mats
        self.bm = bmesh.new(); self.uv_layer = self.bm.loops.layers.uv.new("UVMap")
        self.mat_list = []; self.mat_idx = {}

    def _mi(self, mk):
        if mk not in self.mat_idx:
            self.mat_idx[mk] = len(self.mat_list); self.mat_list.append(self.mats[mk])
        return self.mat_idx[mk]

    def quad(self, p0, p1, p2, p3, mk, uvs=None):
        vs = [self.bm.verts.new(Vector(p)) for p in (p0, p1, p2, p3)]
        f = self.bm.faces.new(vs); f.material_index = self._mi(mk)
        if uvs:
            for lp, uv in zip(f.loops, uvs): lp[self.uv_layer].uv = uv
        return f

    def poly(self, pts, mk, uvs=None):
        vs = [self.bm.verts.new(Vector(p)) for p in pts]
        f = self.bm.faces.new(vs); f.material_index = self._mi(mk)
        if uvs:
            for lp, uv in zip(f.loops, uvs): lp[self.uv_layer].uv = uv
        return f

    def prism(self, pts_xy, z0, z1, mk, skip_b=False, skip_t=False):
        area = sum(pts_xy[i][0]*pts_xy[(i+1)%len(pts_xy)][1] - pts_xy[(i+1)%len(pts_xy)][0]*pts_xy[i][1] for i in range(len(pts_xy)))
        pts = list(pts_xy) if area >= 0 else list(reversed(pts_xy))
        if not skip_b: self.poly([(x, y, z0) for x, y in reversed(pts)], mk)
        if not skip_t: self.poly([(x, y, z1) for x, y in pts], mk)
        n = len(pts)
        for i in range(n):
            x0, y0 = pts[i]; x1, y1 = pts[(i+1)%n]
            self.quad((x0, y0, z0), (x1, y1, z0), (x1, y1, z1), (x0, y0, z1), mk)

    def fbox(self, fr, s0, s1, d0, d1, z0, z1, mk, skip=()):
        """Axis-aligned box inside Frame2D `fr`."""
        if s1 < s0: s0, s1 = s1, s0
        if d1 < d0: d0, d1 = d1, d0
        if z1 < z0: z0, z1 = z1, z0
        if (s1 - s0) < 1e-5 or (d1 - d0) < 1e-5 or (z1 - z0) < 1e-5: return
        p = [fr.pt(s0, d0, z0), fr.pt(s1, d0, z0), fr.pt(s1, d1, z0), fr.pt(s0, d1, z0),
             fr.pt(s0, d0, z1), fr.pt(s1, d0, z1), fr.pt(s1, d1, z1), fr.pt(s0, d1, z1)]
        for tag, q in [("-Z", (p[3],p[2],p[1],p[0])), ("+Z", (p[4],p[5],p[6],p[7])),
                       ("-D", (p[0],p[1],p[5],p[4])), ("+D", (p[2],p[3],p[7],p[6])),
                       ("-S", (p[3],p[0],p[4],p[7])), ("+S", (p[1],p[2],p[6],p[5]))]:
            if tag not in skip: self.quad(*q, mk)

    def cyl_z(self, cx, cy, z0, z1, r0, r1, segs=12, mk="brass", cap_b=True, cap_t=True):
        b = [(cx + r0*math.cos(2*math.pi*i/segs), cy + r0*math.sin(2*math.pi*i/segs), z0) for i in range(segs)]
        t = [(cx + r1*math.cos(2*math.pi*i/segs), cy + r1*math.sin(2*math.pi*i/segs), z1) for i in range(segs)]
        for i in range(segs):
            j = (i + 1) % segs
            self.quad(b[i], b[j], t[j], t[i], mk)
        if cap_b and r0 > 1e-5: self.poly(list(reversed(b)), mk)
        if cap_t and r1 > 1e-5: self.poly(t, mk)

    def cyl_axis(self, p0, p1, rad, mk, segs=10):
        v0, v1 = Vector(p0), Vector(p1); dv = v1 - v0
        if dv.length < 1e-6: return
        ax = dv.normalized()
        ref = Vector((0, 0, 1)) if abs(ax.z) < 0.9 else Vector((1, 0, 0))
        e1 = ax.cross(ref).normalized(); e2 = ax.cross(e1).normalized()
        r0 = [tuple(v0 + rad*(math.cos(2*math.pi*i/segs)*e1 + math.sin(2*math.pi*i/segs)*e2)) for i in range(segs)]
        r1 = [tuple(v1 + rad*(math.cos(2*math.pi*i/segs)*e1 + math.sin(2*math.pi*i/segs)*e2)) for i in range(segs)]
        for i in range(segs):
            j = (i + 1) % segs
            self.quad(r0[i], r0[j], r1[j], r1[i], mk)
        self.poly(list(reversed(r0)), mk); self.poly(r1, mk)

    def uv_sphere(self, cx, cy, cz, rad, mk, segs=12, rings=8):
        rv = [[(cx + rad*math.sin(math.pi*r/rings)*math.cos(2*math.pi*s/segs),
                cy + rad*math.sin(math.pi*r/rings)*math.sin(2*math.pi*s/segs),
                cz + rad*math.cos(math.pi*r/rings)) for s in range(segs)] for r in range(1, rings)]
        top, bot = (cx, cy, cz + rad), (cx, cy, cz - rad)
        for s in range(segs):
            s2 = (s + 1) % segs
            self.poly([top, rv[0][s], rv[0][s2]], mk)
            self.poly([bot, rv[-1][s2], rv[-1][s]], mk)
            for r in range(len(rv) - 1):
                self.quad(rv[r][s], rv[r+1][s], rv[r+1][s2], rv[r][s2], mk)

    def wall_holes(self, fr, s0, s1, d0, d1, z0, z1, holes, mk_out, mk_in, mk_jamb=None):
        """Watertight wall in Frame2D `fr` spanning s=[s0..s1], d=[d0..d1] (d0=exterior -D, d1=interior +D), z=[z0..z1] with rectangular openings."""
        mj = mk_jamb or mk_in
        hs = sorted([(max(s0, a), min(s1, b), max(z0, za), min(z1, zb)) for a, b, za, zb in holes if b > s0 + 1e-4 and a < s1 - 1e-4 and zb > z0 + 1e-4 and za < z1 - 1e-4])
        def emit_seg(sa, sb, za, zb, skip_caps=()):
            if sb - sa < 1e-4 or zb - za < 1e-4: return
            p = [fr.pt(sa, d0, za), fr.pt(sb, d0, za), fr.pt(sb, d1, za), fr.pt(sa, d1, za),
                 fr.pt(sa, d0, zb), fr.pt(sb, d0, zb), fr.pt(sb, d1, zb), fr.pt(sa, d1, zb)]
            self.quad(p[0], p[1], p[5], p[4], mk_out)
            self.quad(p[2], p[3], p[7], p[6], mk_in)
            if "-Z" not in skip_caps: self.quad(p[3], p[2], p[1], p[0], mj)
            if "+Z" not in skip_caps: self.quad(p[4], p[5], p[6], p[7], mj)
            if "-S" not in skip_caps: self.quad(p[3], p[0], p[4], p[7], mj)
            if "+S" not in skip_caps: self.quad(p[1], p[2], p[6], p[5], mj)
        cur = s0
        for a, b, za, zb in hs:
            if a > cur + 1e-4: emit_seg(cur, a, z0, z1)
            if za > z0 + 1e-4: emit_seg(a, b, z0, za, skip_caps=("-S", "+S"))
            if zb < z1 - 1e-4: emit_seg(a, b, zb, z1, skip_caps=("-S", "+S"))
            cur = max(cur, b)
        if s1 > cur + 1e-4: emit_seg(cur, s1, z0, z1)

    def wall_holes_mitered(self, fr, p_out0, p_out1, p_in0, p_in1, z0, z1, holes, mk_out, mk_in, mk_jamb=None, eps=0.0015):
        """Watertight wall spanning p_out0->p_out1 (exterior) and p_in0->p_in1 (mitered interior) with 0 SAT corner overlap."""
        mj = mk_jamb or mk_in
        def proj(p):
            dx, dy = p[0] - fr.ox, p[1] - fr.oy
            return (dx * fr.ux + dy * fr.uy, dx * fr.vx + dy * fr.vy)
        so0, do0 = proj(p_out0); so1, do1 = proj(p_out1)
        si0, di0 = proj(p_in0);  si1, di1 = proj(p_in1)
        d0 = 0.5 * (do0 + do1); d1 = 0.5 * (di0 + di1)
        so0 += eps; si0 += eps; so1 -= eps; si1 -= eps
        s_lo, s_hi = max(so0, si0) + 0.02, min(so1, si1) - 0.02
        hs = sorted([(max(s_lo, a), min(s_hi, b), max(z0, za), min(z1, zb))
                     for a, b, za, zb in holes if b > s_lo + 1e-4 and a < s_hi - 1e-4 and zb > z0 + 1e-4 and za < z1 - 1e-4])
        def emit_trap(oa, ob, ia, ib, za, zb, skip_caps=()):
            if (ob - oa) < 1e-4 or (ib - ia) < 1e-4 or (zb - za) < 1e-4: return
            p = [fr.pt(oa, d0, za), fr.pt(ob, d0, za), fr.pt(ib, d1, za), fr.pt(ia, d1, za),
                 fr.pt(oa, d0, zb), fr.pt(ob, d0, zb), fr.pt(ib, d1, zb), fr.pt(ia, d1, zb)]
            self.quad(p[0], p[1], p[5], p[4], mk_out)
            self.quad(p[2], p[3], p[7], p[6], mk_in)
            if "-Z" not in skip_caps: self.quad(p[3], p[2], p[1], p[0], mj)
            if "+Z" not in skip_caps: self.quad(p[4], p[5], p[6], p[7], mj)
            if "-S" not in skip_caps: self.quad(p[3], p[0], p[4], p[7], mj)
            if "+S" not in skip_caps: self.quad(p[1], p[2], p[6], p[5], mj)
        if not hs:
            emit_trap(so0, so1, si0, si1, z0, z1)
            return
        cur_o, cur_i = so0, si0
        for a, b, za, zb in hs:
            if a > max(cur_o, cur_i) + 1e-4:
                emit_trap(cur_o, a, cur_i, a, z0, z1)
            if za > z0 + 1e-4: emit_trap(a, b, a, b, z0, za, skip_caps=("-S", "+S"))
            if zb < z1 - 1e-4: emit_trap(a, b, a, b, zb, z1, skip_caps=("-S", "+S"))
            cur_o = cur_i = b
        if min(so1, si1) > cur_o + 1e-4:
            emit_trap(cur_o, so1, cur_i, si1, z0, z1)

    def art_panel(self, fr, s0, s1, d0, d1, z0, z1, face_dir, mk_art, mk_frame="walnut"):
        """Framed UV-mapped artwork inside Frame2D `fr`. face_dir: '-D' (outward) or '+D' (inward)."""
        self.fbox(fr, s0, s1, d0, d1, z0, z1, mk_frame)
        uv01 = [(0, 0), (1, 0), (1, 1), (0, 1)]
        pad = 0.045
        if face_dir == "+D":
            df = d1 + 0.004
            self.quad(fr.pt(s1 - pad, df, z0 + pad), fr.pt(s0 + pad, df, z0 + pad),
                      fr.pt(s0 + pad, df, z1 - pad), fr.pt(s1 - pad, df, z1 - pad), mk_art, uvs=uv01)
        else:
            df = d0 - 0.004
            self.quad(fr.pt(s0 + pad, df, z0 + pad), fr.pt(s1 - pad, df, z0 + pad),
                      fr.pt(s1 - pad, df, z1 - pad), fr.pt(s0 + pad, df, z1 - pad), mk_art, uvs=uv01)

    def to_object(self, col, root, recalc=False):
        me = bpy.data.meshes.new(self.name)
        if recalc: bmesh.ops.recalc_face_normals(self.bm, faces=self.bm.faces)
        self.bm.to_mesh(me); self.bm.free()
        for m in self.mat_list: me.materials.append(m)
        obj = bpy.data.objects.new(self.name, me)
        col.objects.link(obj); obj.parent = root
        return obj

def add_area_light(name, col, root, x, y, z, sx, sy, energy, color=(1.0, 0.94, 0.84), rot_z_deg=0.0):
    ld = bpy.data.lights.new(name, type="AREA")
    ld.shape = "RECTANGLE"; ld.size = sx; ld.size_y = sy
    ld.energy = energy; ld.color = color
    obj = bpy.data.objects.new(name, ld)
    obj.location = (x, y, z); obj.rotation_euler = (0.0, 0.0, math.radians(rot_z_deg))
    for attr in ("visible_camera", "visible_glossy", "visible_diffuse", "visible_transmission", "visible_shadow"):
        if hasattr(obj, attr) and attr != "visible_diffuse":
            setattr(obj, attr, False)
    obj.visible_camera = False; obj.visible_glossy = False; obj.visible_transmission = False
    col.objects.link(obj); obj.parent = root
    return obj
