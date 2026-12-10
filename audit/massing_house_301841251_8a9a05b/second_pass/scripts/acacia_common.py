import os, math, bpy, bmesh
from mathutils import Vector

BID = "massing_house_301841251_8a9a05b"
ROOT_WIN = r"C:\Users\Tobin\Documents\Blender\PurdueMap"
TEX_DIR = os.path.join(ROOT_WIN, "audit", BID, "second_pass", "textures")

# Calibrated +0.9105 deg CCW local Acacia grid (<2mm match to all 14 Purdue GIS FID 791 vertices!)
ANG_DEG = 0.9105
ANG_RAD = math.radians(ANG_DEG)
UX, UY = math.cos(ANG_RAD), math.sin(ANG_RAD)   # +East
VX, VY = -math.sin(ANG_RAD), math.cos(ANG_RAD)  # +North

# Elevation Datums calibrated to 2018 5ft LiDAR NDHM & official Renew Acacia drawings (100'-0", 110'-7", 119'-10"):
Z_L1    = 0.85   # Raised 1st Floor (matching 4 concrete steps up to front porch & daylight basement!)
Z_L1C   = 3.92   # 1st Floor ceiling
Z_L2    = 4.08   # 2nd Floor (110'-7" = +3.23m above 1F!)
Z_L2C   = 6.92   # 2nd Floor ceiling
Z_L3    = 7.08   # 3rd Floor (119'-10" = +6.23m above 1F!)
Z_L3C   = 9.65   # 3rd Floor ceiling
Z_EAVE_W = 6.95  # West front main Tudor eave (just above 2F half-timbered wall!)
Z_EAVE_E = 4.15  # East alley lower eave (broken by 5 lower wall dormers + 6 upper roof dormers, sv_01!)
Z_RIDGE  = 12.25 # Steep variegated clay/slate gable roof peak (matching LiDAR p90=11.75 & sv_02!)
Z_NORTH  = 10.65 # North 3-story crenellated flat-roofed brick addition parapet (sv_05!)
Z_TOWER  = 11.15 # SE crenellated castle stair tower battlements (sv_01, sv_02!)
Z_SUN    = 4.12  # SW Sun Room roof / 2F Rooftop Balcony deck (sv_02, sv_04!)
Z_CHIM   = 13.65 # Central brick chimney w/ twin terracotta pots (sv_04, sv_05!)
T_WALL   = 0.34

# Exact wing bounding boxes in A_FRM (s=East, d=North) matching all 14 FID 791 vertices <2mm:
W_NORTH = (-8.71, 10.36, 1.55, 7.44)      # 3-story crenellated red-brick North wing (19.07 x 5.89m)
W_MAIN  = (-4.35, 10.36, -20.67, 1.55)    # Main 2.5-story Tudor Revival house (14.71 x 22.22m)
W_PORCH = (-6.10, -4.35, -8.38, -2.34)    # West illuminated ACACIA entry porch pavilion (1.75 x 6.04m)
W_TOWER = (3.80, 8.26, -24.11, -20.67)    # SE crenellated castle stair tower (4.46 x 3.44m)
W_SUN   = (-4.35, 3.80, -23.85, -20.67)   # SW 1-story arched Sun Room / 2F Rooftop Balcony (8.15 x 3.18m)

class Frame2D:
    def __init__(self, orig, p_end):
        self.ox, self.oy = orig
        dx, dy = p_end[0] - orig[0], p_end[1] - orig[1]
        self.L = math.hypot(dx, dy)
        self.ux, self.uy = dx / self.L, dy / self.L
        self.vx, self.vy = -self.uy, self.ux

    def pt(self, s, d, z=0.0):
        return (self.ox + s * self.ux + d * self.vx, self.oy + s * self.uy + d * self.vy, z)

    def xy(self, s, d):
        return (self.ox + s * self.ux + d * self.vx, self.oy + s * self.uy + d * self.vy)

A_FRM = Frame2D((0.0, 0.0), (UX, UY))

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

def _tex_mat(name, fname, scale=0.45, rough=0.55, bump=0.10, spec=0.25, use_uv=False, emit_str=0.0, use_alpha=False):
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
    m = bpy.data.materials.new("Acacia_Glass_Clear"); m.use_nodes = True
    nt = m.node_tree; nodes = nt.nodes; links = nt.links; nodes.clear()
    out = nodes.new("ShaderNodeOutputMaterial"); mix = nodes.new("ShaderNodeMixShader")
    geo = nodes.new("ShaderNodeNewGeometry"); tr = nodes.new("ShaderNodeBsdfTransparent")
    gl = nodes.new("ShaderNodeBsdfGlass"); gl.inputs["Color"].default_value = (0.80, 0.86, 0.92, 1.0)
    gl.inputs["Roughness"].default_value = 0.03; gl.inputs["IOR"].default_value = 1.48
    mix2 = nodes.new("ShaderNodeMixShader"); mix2.inputs["Fac"].default_value = 0.64
    links.new(gl.outputs["BSDF"], mix2.inputs[1]); links.new(tr.outputs["BSDF"], mix2.inputs[2])
    links.new(geo.outputs["Backfacing"], mix.inputs["Fac"])
    links.new(mix2.outputs["Shader"], mix.inputs[1]); links.new(tr.outputs["BSDF"], mix.inputs[2])
    links.new(mix.outputs["Shader"], out.inputs["Surface"])
    return m

def _glass_frost():
    m = bpy.data.materials.new("Acacia_Glass_Frosted"); m.use_nodes = True
    nt = m.node_tree; nodes = nt.nodes; links = nt.links; nodes.clear()
    out = nodes.new("ShaderNodeOutputMaterial"); mix = nodes.new("ShaderNodeMixShader")
    mix.inputs["Fac"].default_value = 0.45
    bsdf = nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (0.86, 0.90, 0.92, 1.0); bsdf.inputs["Roughness"].default_value = 0.55
    tl = nodes.new("ShaderNodeBsdfTranslucent"); tl.inputs["Color"].default_value = (0.88, 0.92, 0.94, 1.0)
    links.new(bsdf.outputs["BSDF"], mix.inputs[1]); links.new(tl.outputs["BSDF"], mix.inputs[2])
    links.new(mix.outputs["Shader"], out.inputs["Surface"])
    return m

def build_materials():
    return {
        "brick":       _tex_mat("Acacia_Brick", "acacia_brick.png", scale=0.45, rough=0.82, bump=0.20, spec=0.18),
        "roof_tile":   _tex_mat("Acacia_Roof_Tile", "acacia_roof_tile.png", scale=0.48, rough=0.88, bump=0.22, spec=0.14),
        "stucco":      _tex_mat("Acacia_Stucco", "acacia_stucco.png", scale=0.55, rough=0.84, bump=0.08, spec=0.16),
        "limestone":   _tex_mat("Acacia_Limestone", "acacia_limestone.png", scale=0.40, rough=0.78, bump=0.10, spec=0.20),
        "timber":      _pbr("Acacia_Dark_Timber", (0.10, 0.065, 0.042), rough=0.72, spec=0.18),
        "white_sash":  _pbr("Acacia_White_Sash", (0.90, 0.89, 0.86), rough=0.40, spec=0.30),
        "terracotta":  _pbr("Acacia_Chimney_Pot", (0.58, 0.24, 0.14), rough=0.76, spec=0.20),
        "roof_white":  _pbr("Acacia_North_TPO", (0.78, 0.78, 0.76), rough=0.88, spec=0.12),
        "iron":        _pbr("Acacia_Wrought_Iron", (0.045, 0.048, 0.052), rough=0.42, metal=0.88),
        "concrete":    _pbr("Acacia_Concrete", (0.58, 0.57, 0.54), rough=0.88, spec=0.15),
        "asphalt":     _pbr("Acacia_Asphalt", (0.15, 0.15, 0.16), rough=0.92, spec=0.12),
        "mulch":       _pbr("Acacia_Mulch", (0.13, 0.08, 0.05), rough=0.95, spec=0.08),
        "glass":       _glass_clear(),
        "glass_frost": _glass_frost(),
        # Interior & furniture
        "plaster":     _pbr("Acacia_Int_Plaster", (0.90, 0.88, 0.84), rough=0.74, spec=0.16),
        "ceiling":     _pbr("Acacia_Int_Ceiling", (0.92, 0.91, 0.88), rough=0.80, spec=0.14),
        "oak_flr":     _tex_mat("Acacia_Oak_Floor", "acacia_oak_floor.png", scale=0.45, rough=0.36, bump=0.05),
        "terrazzo":    _tex_mat("Acacia_Terrazzo", "acacia_terrazzo.png", scale=0.68, rough=0.22, bump=0.02),
        "subway_tile": _tex_mat("Acacia_Subway_Tile", "acacia_subway_tile.png", scale=0.72, rough=0.18, bump=0.06),
        "bath_flr":    _tex_mat("Acacia_Bath_Floor", "acacia_bath_floor.png", scale=0.62, rough=0.32, bump=0.04),
        "oak_trim":    _pbr("Acacia_Oak_Wood", (0.28, 0.16, 0.075), rough=0.38),
        "walnut":      _pbr("Acacia_Walnut_Wood", (0.11, 0.052, 0.024), rough=0.32),
        "ebony":       _pbr("Acacia_Piano_Ebony", (0.015, 0.015, 0.018), rough=0.08, coat=0.85),
        "leather":     _pbr("Acacia_Leather", (0.22, 0.085, 0.036), rough=0.34, coat=0.26),
        "gold":        _pbr("Acacia_Gold", (0.80, 0.60, 0.14), rough=0.28, metal=0.78),
        "navy":        _pbr("Acacia_Navy_Fabric", (0.06, 0.12, 0.24), rough=0.72),
        "rug_gold":    _pbr("Acacia_Rug_Gold", (0.34, 0.23, 0.075), rough=0.90, spec=0.08),
        "bed_linen":   _pbr("Acacia_Linen", (0.88, 0.87, 0.84), rough=0.84),
        "charcoal":    _pbr("Acacia_Charcoal", (0.15, 0.16, 0.18), rough=0.52),
        "porcelain":   _pbr("Acacia_Porcelain", (0.93, 0.93, 0.91), rough=0.10, coat=0.40),
        "stainless":   _pbr("Acacia_Stainless", (0.64, 0.67, 0.70), rough=0.22, metal=0.95),
        "chrome":      _pbr("Acacia_Chrome", (0.86, 0.88, 0.90), rough=0.08, metal=0.98),
        "brass":       _pbr("Acacia_Brass", (0.78, 0.58, 0.18), rough=0.22, metal=0.94),
        "mirror":      _pbr("Acacia_Mirror", (0.94, 0.96, 0.98), rough=0.015, metal=1.0),
        "soot":        _pbr("Acacia_Hearth_Soot", (0.035, 0.032, 0.030), rough=0.96),
        "ember":       _pbr("Acacia_Fire_Ember", (0.98, 0.34, 0.03), rough=0.55, emit=(1.0, 0.38, 0.04), emit_str=8.5),
        "flame":       _pbr("Acacia_Candle_Flame", (1.0, 0.82, 0.32), rough=0.3, emit=(1.0, 0.72, 0.22), emit_str=6.5),
        "lamp_glow":   _pbr("Acacia_Lamp_Glow", (0.98, 0.92, 0.78), rough=0.38, emit=(1.0, 0.90, 0.72), emit_str=2.6),
        "led_cool":    _pbr("Acacia_LED_Cool", (0.96, 0.98, 1.0), rough=0.35, emit=(0.96, 0.98, 1.0), emit_str=2.5),
        "banker_grn":  _pbr("Acacia_Banker_Glass", (0.015, 0.18, 0.06), rough=0.12, coat=0.6, emit=(0.04, 0.28, 0.09), emit_str=0.45),
        "book_red":    _pbr("Acacia_Book_Burgundy", (0.28, 0.045, 0.045), rough=0.64),
        "book_green":  _pbr("Acacia_Book_Forest", (0.045, 0.16, 0.085), rough=0.64),
        "book_saddle": _pbr("Acacia_Book_Saddle", (0.26, 0.13, 0.055), rough=0.62),
        "book_navy":   _pbr("Acacia_Book_Navy", (0.04, 0.075, 0.16), rough=0.64),
        "glass_dark":  _pbr("Acacia_Washer_Glass", (0.03, 0.035, 0.045), rough=0.06, coat=0.90),
        "basin_shadow": _pbr("Acacia_Basin_Shadow", (0.76, 0.77, 0.78), rough=0.12, coat=0.40),
        "foliage_dk":  _pbr("Acacia_Foliage_Dark", (0.024, 0.074, 0.020), rough=0.80, spec=0.10),
        "foliage_mid": _pbr("Acacia_Foliage_Mid", (0.044, 0.114, 0.028), rough=0.76, spec=0.10),
        "foliage_lt":  _pbr("Acacia_Foliage_Light", (0.070, 0.156, 0.036), rough=0.74, spec=0.10),
        # UV-mapped signage & art
        "tex_porch":    _tex_mat("Acacia_Tex_Porch", "acacia_porch_arch.png", rough=0.42, bump=0.02, use_uv=True, emit_str=0.22, use_alpha=True),
        "tex_patio":    _tex_mat("Acacia_Tex_Patio", "acacia_patio_sign.png", rough=0.38, bump=0.0, use_uv=True),
        "tex_monument": _tex_mat("Acacia_Tex_Monument", "acacia_monument_sign.png", rough=0.45, bump=0.04, use_uv=True),
        "tex_crest":    _tex_mat("Acacia_Tex_Crest", "acacia_lobby_crest.png", rough=0.22, bump=0.0, use_uv=True, use_alpha=True),
        "tex_founders": _tex_mat("Acacia_Tex_Founders", "acacia_founders_wall.png", rough=0.30, bump=0.0, use_uv=True),
        "tex_comp":     _tex_mat("Acacia_Tex_Composite", "acacia_composite.png", rough=0.30, bump=0.0, use_uv=True),
        "tex_charter":  _tex_mat("Acacia_Tex_Charter", "acacia_charter.png", rough=0.35, bump=0.0, use_uv=True),
        "tex_study":    _tex_mat("Acacia_Tex_Study", "acacia_study_board.png", rough=0.22, bump=0.0, use_uv=True),
        "tex_purdue":   _tex_mat("Acacia_Tex_Purdue", "acacia_purdue_art.png", rough=0.35, bump=0.0, use_uv=True),
        "tex_laptop":   _tex_mat("Acacia_Tex_Laptop", "acacia_laptop_ui.png", rough=0.18, bump=0.0, use_uv=True, emit_str=0.65),
        "tex_terry":    _tex_mat("Acacia_Tex_Terry", "acacia_terry_painting.png", rough=0.35, bump=0.0, use_uv=True),
        "tex_vert":     _tex_mat("Acacia_Tex_Vert", "acacia_vert_letters.png", rough=0.45, bump=0.0, use_uv=True, use_alpha=True),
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
        self.fbox(A_FRM, x0, x1, y0, y1, z0, z1, mk, skip=skip)

    def cyl_z(self, cx, cy, z0, z1, r0, r1, segs=16, mk="brass", cap_b=True, cap_t=True):
        b = [(cx + r0*math.cos(2*math.pi*i/segs), cy + r0*math.sin(2*math.pi*i/segs), z0) for i in range(segs)]
        t = [(cx + r1*math.cos(2*math.pi*i/segs), cy + r1*math.sin(2*math.pi*i/segs), z1) for i in range(segs)]
        for i in range(segs):
            j = (i + 1) % segs; self.quad(b[i], b[j], t[j], t[i], mk)
        if cap_b and r0 > 1e-5: self.poly(list(reversed(b)), mk)
        if cap_t and r1 > 1e-5: self.poly(t, mk)

    def cyl_axis(self, p0, p1, rad, mk, segs=10):
        v0, v1 = Vector(p0), Vector(p1); dv = v1 - v0
        if dv.length < 1e-6: return
        ax = dv.normalized(); ref = Vector((0, 0, 1)) if abs(ax.z) < 0.9 else Vector((1, 0, 0))
        e1 = ax.cross(ref).normalized(); e2 = ax.cross(e1).normalized()
        r0 = [tuple(v0 + rad*(math.cos(2*math.pi*i/segs)*e1 + math.sin(2*math.pi*i/segs)*e2)) for i in range(segs)]
        r1 = [tuple(v1 + rad*(math.cos(2*math.pi*i/segs)*e1 + math.sin(2*math.pi*i/segs)*e2)) for i in range(segs)]
        for i in range(segs):
            j = (i + 1) % segs; self.quad(r0[i], r0[j], r1[j], r1[i], mk)
        self.poly(list(reversed(r0)), mk); self.poly(r1, mk)

    def uv_sphere(self, cx, cy, cz, rad, mk, segs=16, rings=10):
        rv = [[(cx + rad*math.sin(math.pi*r/rings)*math.cos(2*math.pi*s/segs),
                cy + rad*math.sin(math.pi*r/rings)*math.sin(2*math.pi*s/segs),
                cz + rad*math.cos(math.pi*r/rings)) for s in range(segs)] for r in range(1, rings)]
        top, bot = (cx, cy, cz + rad), (cx, cy, cz - rad)
        for s in range(segs):
            s2 = (s + 1) % segs
            self.poly([top, rv[0][s], rv[0][s2]], mk); self.poly([bot, rv[-1][s2], rv[-1][s]], mk)
            for r in range(len(rv) - 1): self.quad(rv[r][s], rv[r+1][s], rv[r+1][s2], rv[r][s2], mk)

    def wall_holes(self, fr, s0, s1, d0, d1, z0, z1, holes, mk_out, mk_in, mk_jamb="plaster"):
        hs = sorted([(max(s0, a), min(s1, b), max(z0, za), min(z1, zb)) for a, b, za, zb in holes
                     if b > s0 + 1e-4 and a < s1 - 1e-4 and zb > z0 + 1e-4 and za < z1 - 1e-4])
        def emit_seg(sa, sb, za, zb, skip_caps=()):
            if sb - sa < 1e-4 or zb - za < 1e-4: return
            p = [fr.pt(sa, d0, za), fr.pt(sb, d0, za), fr.pt(sb, d1, za), fr.pt(sa, d1, za),
                 fr.pt(sa, d0, zb), fr.pt(sb, d0, zb), fr.pt(sb, d1, zb), fr.pt(sa, d1, zb)]
            self.quad(p[0], p[1], p[5], p[4], mk_out)
            self.quad(p[2], p[3], p[7], p[6], mk_in)
            if "-Z" not in skip_caps: self.quad(p[3], p[2], p[1], p[0], mk_jamb)
            if "+Z" not in skip_caps: self.quad(p[4], p[5], p[6], p[7], mk_jamb)
            mk_l = mk_out if abs(sa - s0) < 1e-3 else mk_jamb
            mk_r = mk_out if abs(sb - s1) < 1e-3 else mk_jamb
            if "-S" not in skip_caps: self.quad(p[3], p[0], p[4], p[7], mk_l)
            if "+S" not in skip_caps: self.quad(p[1], p[2], p[6], p[5], mk_r)
        cols = []
        for a, b, za, zb in hs:
            if cols and a < cols[-1][1] - 1e-4:
                cols[-1][1] = max(cols[-1][1], b); cols[-1][2].append((za, zb))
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

def add_area_light(name, col, root, x, y, z, sx, sy, energy, color=(1.0, 0.95, 0.86), rot_z_deg=ANG_DEG):
    ld = bpy.data.lights.new(name, type="AREA")
    ld.shape = "RECTANGLE"; ld.size = sx; ld.size_y = sy
    ld.energy = energy; ld.color = color
    obj = bpy.data.objects.new(name, ld)
    obj.location = (x, y, z); obj.rotation_euler = (0.0, 0.0, math.radians(rot_z_deg))
    obj.visible_camera = False; obj.visible_glossy = False; obj.visible_transmission = False; obj.visible_shadow = False
    col.objects.link(obj); obj.parent = root
    return obj
