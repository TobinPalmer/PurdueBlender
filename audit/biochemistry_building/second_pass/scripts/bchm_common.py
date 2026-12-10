import os, math, bpy, bmesh
from mathutils import Vector

BID = "biochemistry_building"
ROOT_WIN = r"C:\Users\Tobin\Documents\Blender\PurdueMap"
TEX_DIR = os.path.join(ROOT_WIN, "audit", BID, "second_pass", "textures")

# Authoritative 34-vertex local Purdue GIS FID 238 footprint (exact match to baseline biochemistry_building.blend!)
FID238_RING = [
    (-7.4354, 28.6690), (-7.3053, 36.3071), (4.6809, 36.0406), (4.6735, 36.9215),
    (23.2480, 36.4048), (22.7644, 20.6656), (23.5321, 20.6733), (22.7111, -7.5285),
    (21.8643, -7.5361), (21.4599, -23.2601), (9.4222, -22.9081), (9.4554, -26.2793),
    (-0.5934, -26.0348), (-0.4896, -22.6608), (-12.7068, -22.1836), (-12.6524, -20.8364),
    (-14.8761, -20.8444), (-14.8800, -22.9110), (-36.3237, -22.2731), (-36.0381, -14.5774),
    (-40.9390, -14.4035), (-40.7741, -10.9352), (-35.9402, -11.1089), (-35.6338, 1.1832),
    (-14.3148, 0.5761), (-14.4784, -6.9919), (-12.2760, -7.0082), (-12.2887, -5.6183),
    (-4.7440, -5.9770), (-4.6089, 4.2855), (3.7188, 4.0107), (4.4380, 28.3692),
    (-2.9456, 28.5721), (-3.1801, 28.5786),
]

# Calibrated 2018 3DEP LiDAR NDHM & Google Street View Elevation Datums (m):
Z_BASE  = 1.65   # Top of raised Indiana limestone daylight basement / Level 1 main floor
Z_L1C   = 5.45   # Level 1 ceiling; Level 2 floor = 5.65
Z_L2    = 5.65
Z_L2C   = 9.55   # Level 2 ceiling; Level 3 floor = 9.75 (aligned w/ exterior limestone belt course!)
Z_L3    = 9.75
Z_L3C   = 12.65  # Level 3 ceiling (underneath 12.95m cornice!)
Z_CORN  = 12.95  # Historic 1938/1952 cornice & eave of terracotta clay-tile hipped mansard
Z_MANS  = 15.30  # Top of terracotta mansard & flat mechanical roof deck (LiDAR p50=14.7..p90=15.6!)
Z_CUP   = 24.10  # Peak of central Brick & Verdigris-Copper Belfry Cupola (LiDAR max=24.11!)
Z_W81   = 13.20  # 1981 West Addition monolithic brick parapet (LiDAR p50=13.02!)
Z_W81_P = 17.85  # 1981 West Addition inset dark-bronze rooftop penthouse (LiDAR p90=17.72..max=17.94!)
Z_WLINK = 14.85  # West projecting stair/connector nose V19..V22 (LiDAR p50=14.81!)
Z_NW1   = 4.65   # NW 1-story brick receiving annex V0..V2 (LiDAR p90=4.68!)
Z_IC1   = 5.30   # Inner-court 1-story cold-room/service annex V27..V30 (LiDAR p25=5.32!)
T_WALL  = 0.38

# Main campus-aligned BCHM building orientation: exact -1.65 deg CCW (verified <0.05m across all 34 FID 238 vertices!)
ANG_DEG = -1.65
ANG_RAD = math.radians(ANG_DEG)
UX, UY = math.cos(ANG_RAD), math.sin(ANG_RAD)   # Building +East axis (~+X)
VX, VY = -math.sin(ANG_RAD), math.cos(ANG_RAD)  # Building +North axis (~+Y)

class Frame2D:
    """2D wing coordinate frame: (s along wall, d inward perpendicular, z) -> local (X, Y, Z)."""
    def __init__(self, orig, p_end):
        self.ox, self.oy = orig
        dx, dy = p_end[0] - orig[0], p_end[1] - orig[1]
        self.L = math.hypot(dx, dy)
        self.ux, self.uy = dx / self.L, dy / self.L
        self.vx, self.vy = -self.uy, self.ux  # Leftward inward normal

    def pt(self, s, d, z=0.0):
        return (self.ox + s * self.ux + d * self.vx, self.oy + s * self.uy + d * self.vy, z)

    def xy(self, s, d):
        return (self.ox + s * self.ux + d * self.vx, self.oy + s * self.uy + d * self.vy)

# Master BCHM aligned frame anchored at (0, 0) along the exact -1.65 deg building grid!
B_FRM = Frame2D((0.0, 0.0), (UX, UY))

# Exact wing bounding boxes in B_FRM (s=East, d=North) calibrated <0.05m to all 34 FID 238 vertices:
#   East-North Historic Wing (1952+1938):  s=[3.62..22.14],   d=[-22.63..37.05]  (East center bay proj s=[22.14..22.92], d=[-6.88..21.33])
#   South Historic Wing (1938 West leg):   s=[-12.06..3.62],  d=[-22.63..-6.00]
#   South Portico Pavilion (V10..V13):     s=[0.16..10.14],   d=[-26.02..-22.63]
#   SE Glass Connector (V15..V17/25..27):  s=[-14.27..-12.06],d=[-21.23..-7.38]
#   1981 West Research Wing (V17..V25):    s=[-35.65..-14.27],d=[-23.32..0.16]
#   1981 West Projecting Stair (V19..V22): s=[-40.48..-35.65],d=[-15.59..-12.12]
#   NW 1-Story Brick Annex (V00..V02):     s=[-8.30..3.62],   d=[28.47..36.12]
#   Inner-Court 1-Story Annex (V28..V30):  s=[-4.65..3.62],   d=[-6.00..4.13]
W_EN   = (3.62, 22.14, -22.63, 37.05)
W_EP   = (22.14, 22.92, -6.88, 21.33)
W_SH   = (-12.06, 3.62, -22.63, -6.00)
W_SP   = (0.16, 10.14, -26.02, -22.63)
W_CONN = (-14.27, -12.06, -21.23, -7.38)
W_W81  = (-35.65, -14.27, -23.32, 0.16)
W_WN   = (-40.48, -35.65, -15.59, -12.12)
W_NW1  = (-8.30, 3.62, 28.47, 36.12)
W_IC1  = (-4.65, 3.62, -6.00, 4.13)

def _pbr(name, rgb, rough=0.5, metal=0.0, coat=0.0, spec=0.4, emit=None, emit_str=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    bsdf = m.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (*rgb, 1.0)
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metal
    if "Specular IOR Level" in bsdf.inputs: bsdf.inputs["Specular IOR Level"].default_value = spec
    if coat > 0 and "Coat Weight" in bsdf.inputs: bsdf.inputs["Coat Weight"].default_value = coat
    if emit and emit_str > 0:
        bsdf.inputs["Emission Color"].default_value = (*emit, 1.0)
        bsdf.inputs["Emission Strength"].default_value = emit_str
    return m

def _tex_mat(name, fname, scale=0.45, rough=0.55, bump=0.10, spec=0.30, use_uv=False, emit_str=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; nodes = nt.nodes; links = nt.links
    bsdf = nodes["Principled BSDF"]; bsdf.inputs["Roughness"].default_value = rough
    if "Specular IOR Level" in bsdf.inputs: bsdf.inputs["Specular IOR Level"].default_value = spec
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
    if emit_str > 0:
        links.new(tex.outputs["Color"], bsdf.inputs["Emission Color"])
        bsdf.inputs["Emission Strength"].default_value = emit_str
    if bump > 0:
        bmp = nodes.new("ShaderNodeBump"); bmp.inputs["Strength"].default_value = bump; bmp.inputs["Distance"].default_value = 0.015
        links.new(tex.outputs["Color"], bmp.inputs["Height"]); links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    return m

def _glass_clear():
    m = bpy.data.materials.new("BCHM_Glass_Clear"); m.use_nodes = True
    nt = m.node_tree; nodes = nt.nodes; links = nt.links; nodes.clear()
    out = nodes.new("ShaderNodeOutputMaterial"); mix = nodes.new("ShaderNodeMixShader")
    geo = nodes.new("ShaderNodeNewGeometry"); tr = nodes.new("ShaderNodeBsdfTransparent")
    gl = nodes.new("ShaderNodeBsdfGlass"); gl.inputs["Color"].default_value = (0.78, 0.86, 0.94, 1.0)
    gl.inputs["Roughness"].default_value = 0.03; gl.inputs["IOR"].default_value = 1.48
    mix2 = nodes.new("ShaderNodeMixShader"); mix2.inputs["Fac"].default_value = 0.62
    links.new(gl.outputs["BSDF"], mix2.inputs[1]); links.new(tr.outputs["BSDF"], mix2.inputs[2])
    links.new(geo.outputs["Backfacing"], mix.inputs["Fac"])
    links.new(mix2.outputs["Shader"], mix.inputs[1]); links.new(tr.outputs["BSDF"], mix.inputs[2])
    links.new(mix.outputs["Shader"], out.inputs["Surface"])
    return m

def _glass_frost():
    m = bpy.data.materials.new("BCHM_Glass_Frosted"); m.use_nodes = True
    nt = m.node_tree; nodes = nt.nodes; links = nt.links; nodes.clear()
    out = nodes.new("ShaderNodeOutputMaterial"); mix = nodes.new("ShaderNodeMixShader")
    mix.inputs["Fac"].default_value = 0.45
    bsdf = nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (0.84, 0.89, 0.92, 1.0); bsdf.inputs["Roughness"].default_value = 0.55
    tl = nodes.new("ShaderNodeBsdfTranslucent"); tl.inputs["Color"].default_value = (0.88, 0.92, 0.94, 1.0)
    links.new(bsdf.outputs["BSDF"], mix.inputs[1]); links.new(tl.outputs["BSDF"], mix.inputs[2])
    links.new(mix.outputs["Shader"], out.inputs["Surface"])
    return m

def build_materials():
    return {
        "brick_red":   _tex_mat("BCHM_Brick_1938", "bchm_brick_red.png", scale=0.42, rough=0.80, bump=0.18, spec=0.20),
        "brick_1981":  _tex_mat("BCHM_Brick_1981", "bchm_brick_1981.png", scale=0.42, rough=0.82, bump=0.16, spec=0.20),
        "limestone":   _tex_mat("BCHM_Limestone", "bchm_limestone.png", scale=0.38, rough=0.78, bump=0.10, spec=0.22),
        "clay_tile":   _tex_mat("BCHM_Clay_Tile", "bchm_clay_tile.png", scale=0.50, rough=0.82, bump=0.22, spec=0.18),
        "verdigris":   _tex_mat("BCHM_Verdigris_Copper", "bchm_verdigris.png", scale=0.65, rough=0.58, bump=0.12, spec=0.28),
        "glass_block": _tex_mat("BCHM_Glass_Block", "bchm_glass_block.png", scale=0.75, rough=0.25, bump=0.14, spec=0.45),
        "bronze":      _pbr("BCHM_Dark_Bronze", (0.12, 0.10, 0.085), rough=0.38, metal=0.72),
        "white_sash":  _pbr("BCHM_White_Sash", (0.88, 0.87, 0.84), rough=0.42, spec=0.30),
        "roof_dark":   _pbr("BCHM_Roof_Membrane", (0.14, 0.145, 0.155), rough=0.92, spec=0.10),
        "roof_white":  _pbr("BCHM_Roof_TPO", (0.76, 0.76, 0.74), rough=0.88, spec=0.12),
        "galv":        _pbr("BCHM_Galvanized", (0.58, 0.60, 0.62), rough=0.35, metal=0.85),
        "concrete":    _pbr("BCHM_Concrete", (0.56, 0.55, 0.52), rough=0.88, spec=0.15),
        "asphalt":     _pbr("BCHM_Asphalt", (0.14, 0.14, 0.15), rough=0.92, spec=0.12),
        "mulch":       _pbr("BCHM_Mulch", (0.14, 0.085, 0.055), rough=0.95, spec=0.08),
        "iron":        _pbr("BCHM_Wrought_Iron", (0.05, 0.055, 0.06), rough=0.42, metal=0.88),
        "glass":       _glass_clear(),
        "glass_frost": _glass_frost(),
        # Interior materials
        "plaster":     _pbr("BCHM_Int_Plaster", (0.88, 0.87, 0.84), rough=0.74, spec=0.18),
        "ceiling":     _pbr("BCHM_Int_Ceiling", (0.91, 0.90, 0.88), rough=0.80, spec=0.14),
        "terrazzo":    _tex_mat("BCHM_Terrazzo", "bchm_terrazzo.png", scale=0.72, rough=0.22, bump=0.02),
        "lab_flr":     _tex_mat("BCHM_Lab_Floor", "bchm_lab_floor.png", scale=0.55, rough=0.36, bump=0.03),
        "oak_flr":     _tex_mat("BCHM_Oak_Floor", "bchm_oak_plank.png", scale=0.42, rough=0.38, bump=0.05),
        "subway_tile": _tex_mat("BCHM_Subway_Tile", "bchm_subway_tile.png", scale=0.72, rough=0.18, bump=0.06),
        "epoxy_blk":   _pbr("BCHM_Lab_Epoxy", (0.045, 0.048, 0.052), rough=0.26, coat=0.25),
        "carpet_aud":  _pbr("BCHM_Carpet_Aud", (0.14, 0.16, 0.20), rough=0.92, spec=0.08),
        "amber_liq":   _pbr("BCHM_Amber_Reagent", (0.68, 0.34, 0.04), rough=0.12, coat=0.6),
        "cobalt_liq":  _pbr("BCHM_Cobalt_Reagent", (0.04, 0.22, 0.68), rough=0.12, coat=0.6),
        "oak_trim":    _pbr("BCHM_Oak_Wood", (0.44, 0.29, 0.15), rough=0.40),
        "walnut":      _pbr("BCHM_Walnut_Wood", (0.20, 0.12, 0.065), rough=0.36),
        "navy":        _pbr("BCHM_Navy_Accent", (0.06, 0.12, 0.26), rough=0.68),
        "gold":        _pbr("BCHM_Purdue_Gold", (0.76, 0.56, 0.14), rough=0.30, metal=0.72),
        "leather":     _pbr("BCHM_Leather", (0.28, 0.13, 0.07), rough=0.38, coat=0.20),
        "safety_yel":  _pbr("BCHM_Safety_Yellow", (0.84, 0.62, 0.04), rough=0.36),
        "safety_grn":  _pbr("BCHM_Safety_Green", (0.04, 0.42, 0.16), rough=0.36),
        "lab_blue":    _pbr("BCHM_Lab_Blue", (0.08, 0.24, 0.48), rough=0.42),
        "porcelain":   _pbr("BCHM_Porcelain", (0.92, 0.92, 0.90), rough=0.10, coat=0.40),
        "stainless":   _pbr("BCHM_Stainless", (0.64, 0.67, 0.70), rough=0.22, metal=0.95),
        "chrome":      _pbr("BCHM_Chrome", (0.86, 0.88, 0.90), rough=0.08, metal=0.98),
        "brass":       _pbr("BCHM_Brass", (0.78, 0.58, 0.18), rough=0.22, metal=0.94),
        "mirror":      _pbr("BCHM_Mirror", (0.94, 0.96, 0.98), rough=0.015, metal=1.0),
        "charcoal":    _pbr("BCHM_Charcoal", (0.16, 0.18, 0.20), rough=0.50),
        "banker_grn":  _pbr("BCHM_Banker_Glass", (0.015, 0.18, 0.06), rough=0.12, coat=0.6, emit=(0.04, 0.28, 0.09), emit_str=0.45),
        "lamp_glow":   _pbr("BCHM_Lamp_Glow", (0.96, 0.93, 0.84), rough=0.42, emit=(1.0, 0.92, 0.76), emit_str=2.4),
        "led_cool":    _pbr("BCHM_LED_Cool", (0.96, 0.98, 1.0), rough=0.35, emit=(0.96, 0.98, 1.0), emit_str=2.6),
        "book_red":    _pbr("BCHM_Book_Red", (0.46, 0.08, 0.07), rough=0.68),
        "book_green":  _pbr("BCHM_Book_Green", (0.08, 0.28, 0.14), rough=0.68),
        "foliage_dk":  _pbr("BCHM_Foliage_Dark", (0.024, 0.074, 0.020), rough=0.80, spec=0.10),
        "foliage_mid": _pbr("BCHM_Foliage_Mid", (0.044, 0.114, 0.028), rough=0.76, spec=0.10),
        "foliage_lt":  _pbr("BCHM_Foliage_Light", (0.070, 0.156, 0.036), rough=0.74, spec=0.10),
        # UV-mapped TrueType signage & displays
        "tex_sign_s":   _tex_mat("BCHM_Tex_Sign_South", "bchm_sign_south.png", rough=0.74, bump=0.04, use_uv=True),
        "tex_sign_e":   _tex_mat("BCHM_Tex_Sign_East", "bchm_sign_east.png", rough=0.74, bump=0.04, use_uv=True),
        "tex_spandrel": _tex_mat("BCHM_Tex_Spandrel", "bchm_spandrel_relief.png", rough=0.76, bump=0.12, use_uv=True),
        "tex_plaque":   _tex_mat("BCHM_Tex_Plaque", "bchm_lobby_plaque.png", rough=0.30, bump=0.0, use_uv=True),
        "tex_lecture":  _tex_mat("BCHM_Tex_Lecture", "bchm_lecture_screen.png", rough=0.18, bump=0.0, use_uv=True, emit_str=0.85),
        "tex_wb":       _tex_mat("BCHM_Tex_Whiteboard", "bchm_lab_whiteboard.png", rough=0.22, bump=0.0, use_uv=True),
        "tex_safety":   _tex_mat("BCHM_Tex_Safety", "bchm_safety_poster.png", rough=0.35, bump=0.0, use_uv=True),
        "tex_ms":       _tex_mat("BCHM_Tex_MS", "bchm_ms_screen.png", rough=0.18, bump=0.0, use_uv=True, emit_str=0.75),
        "tex_purdue":   _tex_mat("BCHM_Tex_Purdue", "bchm_purdue_art.png", rough=0.35, bump=0.0, use_uv=True),
        "tex_comp":     _tex_mat("BCHM_Tex_Composite", "bchm_composite.png", rough=0.30, bump=0.0, use_uv=True),
        "tex_laptop":   _tex_mat("BCHM_Tex_Laptop", "bchm_laptop_ui.png", rough=0.18, bump=0.0, use_uv=True, emit_str=0.65),
        "tex_coldroom": _tex_mat("BCHM_Tex_Coldroom", "bchm_coldroom_sign.png", rough=0.30, bump=0.0, use_uv=True),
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

    def fbox(self, fr, s0, s1, d0, d1, z0, z1, mk, skip=()):
        if s1 < s0: s0, s1 = s1, s0
        if d1 < d0: d0, d1 = d1, d0
        if z1 < z0: z0, z1 = z1, z0
        if (s1 - s0) < 1e-5 or (d1 - d0) < 1e-5 or (z1 - z0) < 1e-5: return
        p = [fr.pt(s0, d0, z0), fr.pt(s1, d0, z0), fr.pt(s1, d1, z0), fr.pt(s0, d1, z0),
             fr.pt(s0, d0, z1), fr.pt(s1, d0, z1), fr.pt(s1, d1, z1), fr.pt(s0, d1, z1)]
        vs = [self.bm.verts.new(Vector(pt)) for pt in p]
        mi = self._mi(mk)
        for tag, idxs in [("-Z", (3,2,1,0)), ("+Z", (4,5,6,7)),
                          ("-D", (0,1,5,4)), ("+D", (2,3,7,6)),
                          ("-S", (3,0,4,7)), ("+S", (1,2,6,5))]:
            if tag not in skip:
                f = self.bm.faces.new([vs[i] for i in idxs]); f.material_index = mi

    def box(self, x0, x1, y0, y1, z0, z1, mk, skip=()):
        """Box aligned to BCHM's exact 1.65-deg building grid B_FRM."""
        self.fbox(B_FRM, x0, x1, y0, y1, z0, z1, mk, skip=skip)

    def cyl_z(self, cx, cy, z0, z1, r0, r1, segs=16, mk="brass", cap_b=True, cap_t=True):
        b = [(cx + r0*math.cos(2*math.pi*i/segs), cy + r0*math.sin(2*math.pi*i/segs), z0) for i in range(segs)]
        t = [(cx + r1*math.cos(2*math.pi*i/segs), cy + r1*math.sin(2*math.pi*i/segs), z1) for i in range(segs)]
        for i in range(segs):
            j = (i + 1) % segs; self.quad(b[i], b[j], t[j], t[i], mk)
        if cap_b and r0 > 1e-5: self.poly(list(reversed(b)), mk)
        if cap_t and r1 > 1e-5: self.poly(t, mk)

    def cyl_axis(self, p0, p1, rad, mk, segs=12):
        v0, v1 = Vector(p0), Vector(p1); dv = v1 - v0
        if dv.length < 1e-6: return
        ax = dv.normalized(); ref = Vector((0, 0, 1)) if abs(ax.z) < 0.9 else Vector((1, 0, 0))
        e1 = ax.cross(ref).normalized(); e2 = ax.cross(e1).normalized()
        r0 = [tuple(v0 + rad*(math.cos(2*math.pi*i/segs)*e1 + math.sin(2*math.pi*i/segs)*e2)) for i in range(segs)]
        r1 = [tuple(v1 + rad*(math.cos(2*math.pi*i/segs)*e1 + math.sin(2*math.pi*i/segs)*e2)) for i in range(segs)]
        for i in range(segs):
            j = (i + 1) % segs; self.quad(r0[i], r0[j], r1[j], r1[i], mk)
        self.poly(list(reversed(r0)), mk); self.poly(r1, mk)

    def uv_sphere(self, cx, cy, cz, rad, mk, segs=14, rings=10):
        rv = [[(cx + rad*math.sin(math.pi*r/rings)*math.cos(2*math.pi*s/segs),
                cy + rad*math.sin(math.pi*r/rings)*math.sin(2*math.pi*s/segs),
                cz + rad*math.cos(math.pi*r/rings)) for s in range(segs)] for r in range(1, rings)]
        top, bot = (cx, cy, cz + rad), (cx, cy, cz - rad)
        for s in range(segs):
            s2 = (s + 1) % segs
            self.poly([top, rv[0][s], rv[0][s2]], mk); self.poly([bot, rv[-1][s2], rv[-1][s]], mk)
            for r in range(len(rv) - 1): self.quad(rv[r][s], rv[r+1][s], rv[r+1][s2], rv[r][s2], mk)

    def wall_holes(self, fr, s0, s1, d0, d1, z0, z1, holes, mk_out, mk_in, mk_jamb=None):
        mj = mk_jamb or mk_in
        hs = sorted([(max(s0, a), min(s1, b), max(z0, za), min(z1, zb)) for a, b, za, zb in holes
                     if b > s0 + 1e-4 and a < s1 - 1e-4 and zb > z0 + 1e-4 and za < z1 - 1e-4])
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
        # Group overlapping/identical s-intervals into columns so stacked multi-floor windows (L1+L2) cut cleanly!
        cols = []
        for a, b, za, zb in hs:
            if cols and a < cols[-1][1] - 1e-4:
                cols[-1][1] = max(cols[-1][1], b)
                cols[-1][2].append((za, zb))
            else:
                cols.append([a, b, [(za, zb)]])
        cur = s0
        for a, b, z_spans in cols:
            if a > cur + 1e-4: emit_seg(cur, a, z0, z1)
            z_cur = z0
            for za, zb in sorted(z_spans):
                if za > z_cur + 1e-4: emit_seg(a, b, z_cur, za, skip_caps=("-S", "+S"))
                z_cur = max(z_cur, zb)
            if z1 > z_cur + 1e-4: emit_seg(a, b, z_cur, z1, skip_caps=("-S", "+S"))
            cur = max(cur, b)
        if s1 > cur + 1e-4: emit_seg(cur, s1, z0, z1)

    def art_panel(self, fr, s0, s1, d0, d1, z0, z1, face_dir, mk_art, mk_frame="walnut"):
        self.fbox(fr, s0, s1, d0, d1, z0, z1, mk_frame)
        uv01 = [(0, 0), (1, 0), (1, 1), (0, 1)]; pad = 0.04
        if face_dir == "+D":
            df = d1 + 0.004
            self.quad(fr.pt(s1 - pad, df, z0 + pad), fr.pt(s0 + pad, df, z0 + pad),
                      fr.pt(s0 + pad, df, z1 - pad), fr.pt(s1 - pad, df, z1 - pad), mk_art, uvs=uv01)
        else:
            df = d0 - 0.004
            self.quad(fr.pt(s0 + pad, df, z0 + pad), fr.pt(s1 - pad, df, z0 + pad),
                      fr.pt(s1 - pad, df, z1 - pad), fr.pt(s0 + pad, df, z1 - pad), mk_art, uvs=uv01)

    def to_object(self, col, root):
        me = bpy.data.meshes.new(self.name)
        self.bm.to_mesh(me); self.bm.free()
        for m in self.mat_list: me.materials.append(m)
        obj = bpy.data.objects.new(self.name, me)
        col.objects.link(obj); obj.parent = root
        return obj

def add_area_light(name, col, root, x, y, z, sx, sy, energy, color=(1.0, 0.96, 0.90), rot_z_deg=ANG_DEG):
    ld = bpy.data.lights.new(name, type="AREA")
    ld.shape = "RECTANGLE"; ld.size = sx; ld.size_y = sy
    ld.energy = energy; ld.color = color
    obj = bpy.data.objects.new(name, ld)
    obj.location = (x, y, z); obj.rotation_euler = (0.0, 0.0, math.radians(rot_z_deg))
    obj.visible_camera = False; obj.visible_glossy = False; obj.visible_transmission = False; obj.visible_shadow = False
    col.objects.link(obj); obj.parent = root
    return obj
