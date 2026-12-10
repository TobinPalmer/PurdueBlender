import os, math, bpy, bmesh
from mathutils import Vector

BID = "life_science_plant_and_soils_laboratory"
ROOT_WIN = r"C:\Users\Tobin\Documents\Blender\PurdueMap"
TEX_DIR = os.path.join(ROOT_WIN, "audit", BID, "second_pass", "textures")

# Calibrated -0.7708 deg CW local LSPS grid matching all 12 Purdue GIS FID 917 vertices!
ANG_DEG = -0.7708
ANG_RAD = math.radians(ANG_DEG)
UX, UY = math.cos(ANG_RAD), math.sin(ANG_RAD)   # +East along 61.8m bar
VX, VY = -math.sin(ANG_RAD), math.cos(ANG_RAD)  # +North across 16.6m depth

# Exact 2018 5-ft Indiana 3DEP LiDAR NDHM & sv_01/sv_02 Vertical Datums!
Z_B     = -3.45  # Basement Walk-In Climate-Controlled Seed Storage Vault floor
Z_BC    = -0.22  # Basement ceiling
Z_L1    =  0.00  # 1st Floor (Room 101 PPDL, Sample Dryers, Soil Grinders, Soil Chem Lab)
Z_L1C   =  3.62  # 1st Floor ceiling
Z_L2    =  3.80  # 2nd Floor (Plant Genetics Lab, Growth Chambers, Seminar, Offices)
Z_L2C   =  7.38  # 2nd Floor ceiling
Z_ROOF  =  7.62  # Main flat white TPO roof deck (LiDAR p50 = 7.63m!)
Z_PARA  =  7.88  # Limestone parapet coping top (sv_02!)
Z_NLINK =  8.38  # North 2-story Lilly Hall brick connector parapet (LiDAR p50 = 8.42m!)
Z_SLINK =  3.64  # South 1-story Greenhouse connector roof (LiDAR p50 = 3.61m!)
T_WALL  =  0.34

# Exact 12-vertex cruciform wing boxes in A_FRM (s=East, d=North):
W_MAIN  = (-30.83, 30.98, -12.91, 3.72)    # 61.81m x 16.63m main 2-story lab bar
W_NLINK = (-3.00,  0.42,   3.66, 17.78)    # 3.42m x 14.12m 2-story North Lilly Hall link
W_SLINK = (-3.66,  0.56, -17.79, -12.91)   # 4.22m x 4.88m 1-story South Greenhouse link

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
    if use_alpha: links.new(tex.outputs["Alpha"], bsdf.inputs["Alpha"])
    if emit_str > 0:
        links.new(tex.outputs["Color"], bsdf.inputs["Emission Color"])
        bsdf.inputs["Emission Strength"].default_value = emit_str
    if bump > 0:
        bmp = nodes.new("ShaderNodeBump"); bmp.inputs["Strength"].default_value = bump; bmp.inputs["Distance"].default_value = 0.015
        links.new(tex.outputs["Color"], bmp.inputs["Height"]); links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    return m

def _glass_clear():
    m = bpy.data.materials.new("LSPS_Glass_Clear"); m.use_nodes = True
    nt = m.node_tree; nodes = nt.nodes; links = nt.links; nodes.clear()
    out = nodes.new("ShaderNodeOutputMaterial"); mix = nodes.new("ShaderNodeMixShader")
    geo = nodes.new("ShaderNodeNewGeometry"); tr = nodes.new("ShaderNodeBsdfTransparent")
    gl = nodes.new("ShaderNodeBsdfGlass"); gl.inputs["Color"].default_value = (0.76, 0.85, 0.88, 1.0)
    gl.inputs["Roughness"].default_value = 0.03; gl.inputs["IOR"].default_value = 1.48
    mix2 = nodes.new("ShaderNodeMixShader"); mix2.inputs["Fac"].default_value = 0.62
    links.new(gl.outputs["BSDF"], mix2.inputs[1]); links.new(tr.outputs["BSDF"], mix2.inputs[2])
    links.new(geo.outputs["Backfacing"], mix.inputs["Fac"])
    links.new(mix2.outputs["Shader"], mix.inputs[1]); links.new(tr.outputs["BSDF"], mix.inputs[2])
    links.new(mix.outputs["Shader"], out.inputs["Surface"])
    return m

def _glass_frost():
    m = bpy.data.materials.new("LSPS_Glass_Frosted"); m.use_nodes = True
    nt = m.node_tree; nodes = nt.nodes; links = nt.links; nodes.clear()
    out = nodes.new("ShaderNodeOutputMaterial"); mix = nodes.new("ShaderNodeMixShader")
    mix.inputs["Fac"].default_value = 0.45
    bsdf = nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (0.86, 0.90, 0.92, 1.0); bsdf.inputs["Roughness"].default_value = 0.52
    tl = nodes.new("ShaderNodeBsdfTranslucent"); tl.inputs["Color"].default_value = (0.88, 0.92, 0.94, 1.0)
    links.new(bsdf.outputs["BSDF"], mix.inputs[1]); links.new(tl.outputs["BSDF"], mix.inputs[2])
    links.new(mix.outputs["Shader"], out.inputs["Surface"])
    return m

def build_materials():
    return {
        "brick":        _tex_mat("LSPS_Brick", "lsps_brick.png", scale=0.45, rough=0.82, bump=0.20, spec=0.18),
        "limestone":    _tex_mat("LSPS_Limestone", "lsps_limestone.png", scale=0.40, rough=0.78, bump=0.10, spec=0.20),
        "tpo_roof":     _tex_mat("LSPS_TPO_Roof", "lsps_tpo_roof.png", scale=0.22, rough=0.86, bump=0.04, spec=0.14),
        "louver":       _tex_mat("LSPS_Louver", "lsps_louver.png", rough=0.52, bump=0.18, use_uv=True),
        "alum":         _pbr("LSPS_Aluminum_Sash", (0.76, 0.78, 0.80), rough=0.32, metal=0.72),
        "galv":         _pbr("LSPS_Galvanized_Steel", (0.64, 0.66, 0.68), rough=0.38, metal=0.84),
        "door_gray":    _pbr("LSPS_Entry_Door_Gray", (0.78, 0.79, 0.78), rough=0.44, spec=0.32),
        "iron":         _pbr("LSPS_Dark_Steel", (0.06, 0.065, 0.07), rough=0.42, metal=0.86),
        "concrete":     _pbr("LSPS_Concrete", (0.58, 0.58, 0.56), rough=0.88, spec=0.15),
        "asphalt":      _pbr("LSPS_Asphalt", (0.16, 0.16, 0.17), rough=0.92, spec=0.12),
        "mulch":        _pbr("LSPS_Mulch", (0.14, 0.09, 0.06), rough=0.95, spec=0.08),
        "xfmr_green":   _pbr("LSPS_Transformer_Green", (0.08, 0.18, 0.11), rough=0.52, metal=0.35),
        "bollard_yel":  _pbr("LSPS_Bollard_Yellow", (0.86, 0.64, 0.04), rough=0.36, coat=0.25),
        "hydrant_red":  _pbr("LSPS_Hydrant_Red", (0.62, 0.08, 0.06), rough=0.36, coat=0.30),
        "glass":        _glass_clear(),
        "glass_frost":  _glass_frost(),
        # Interior surfaces & lab equipment
        "plaster":      _pbr("LSPS_Int_Drywall", (0.91, 0.91, 0.89), rough=0.74, spec=0.16),
        "ceiling":      _pbr("LSPS_Int_Ceiling", (0.93, 0.93, 0.92), rough=0.80, spec=0.14),
        "terrazzo":     _tex_mat("LSPS_Terrazzo", "lsps_terrazzo.png", scale=0.62, rough=0.24, bump=0.02),
        "lab_floor":    _tex_mat("LSPS_Lab_Floor", "lsps_lab_floor.png", scale=0.55, rough=0.34, bump=0.03),
        "oak_flr":      _tex_mat("LSPS_Oak_Floor", "lsps_oak_floor.png", scale=0.45, rough=0.36, bump=0.05),
        "concrete_flr": _tex_mat("LSPS_Concrete_Floor", "lsps_concrete_flr.png", scale=0.45, rough=0.65, bump=0.05),
        "subway_tile":  _tex_mat("LSPS_Subway_Tile", "lsps_subway_tile.png", scale=0.72, rough=0.18, bump=0.06),
        "bath_flr":     _tex_mat("LSPS_Bath_Floor", "lsps_bath_floor.png", scale=0.62, rough=0.32, bump=0.04),
        "epoxy_blk":    _pbr("LSPS_Lab_Epoxy", (0.045, 0.048, 0.052), rough=0.22, coat=0.35),
        "oak_trim":     _pbr("LSPS_Lab_Oak", (0.46, 0.30, 0.15), rough=0.36),
        "walnut":       _pbr("LSPS_Walnut", (0.16, 0.085, 0.042), rough=0.34),
        "enamel_wht":   _pbr("LSPS_Enamel_White", (0.89, 0.90, 0.89), rough=0.24, coat=0.35),
        "enamel_tan":   _pbr("LSPS_Dryer_Tan", (0.72, 0.69, 0.63), rough=0.34, metal=0.25),
        "grinder_blu":  _pbr("LSPS_Grinder_Slate", (0.16, 0.24, 0.32), rough=0.38, metal=0.55),
        "stainless":    _pbr("LSPS_Stainless", (0.68, 0.71, 0.74), rough=0.20, metal=0.95),
        "chrome":       _pbr("LSPS_Chrome", (0.86, 0.88, 0.90), rough=0.08, metal=0.98),
        "brass":        _pbr("LSPS_Brass", (0.78, 0.58, 0.18), rough=0.22, metal=0.94),
        "charcoal":     _pbr("LSPS_Charcoal", (0.15, 0.16, 0.18), rough=0.50),
        "porcelain":    _pbr("LSPS_Porcelain", (0.93, 0.93, 0.91), rough=0.10, coat=0.40),
        "basin_shadow": _pbr("LSPS_Basin_Shadow", (0.76, 0.77, 0.78), rough=0.12, coat=0.40),
        "mirror":       _pbr("LSPS_Mirror", (0.94, 0.96, 0.98), rough=0.015, metal=1.0),
        "soil_dk":      _pbr("LSPS_Soil_Dark", (0.12, 0.08, 0.05), rough=0.94),
        "soil_lt":      _pbr("LSPS_Soil_Clay", (0.38, 0.24, 0.14), rough=0.90),
        "bin_blue":     _pbr("LSPS_Seed_Bin_Blue", (0.10, 0.26, 0.48), rough=0.42),
        "bin_gold":     _pbr("LSPS_Seed_Bin_Gold", (0.72, 0.54, 0.12), rough=0.42),
        "bin_green":    _pbr("LSPS_Seed_Bin_Green", (0.12, 0.36, 0.18), rough=0.42),
        "navy":         _pbr("LSPS_Navy_Fabric", (0.06, 0.12, 0.24), rough=0.72),
        "book_red":     _pbr("LSPS_Book_Red", (0.30, 0.055, 0.05), rough=0.64),
        "book_green":   _pbr("LSPS_Book_Green", (0.055, 0.18, 0.095), rough=0.64),
        "book_saddle":  _pbr("LSPS_Book_Saddle", (0.28, 0.14, 0.06), rough=0.62),
        "led_cool":     _pbr("LSPS_LED_Cool", (0.96, 0.98, 1.0), rough=0.35, emit=(0.96, 0.98, 1.0), emit_str=2.6),
        "grow_glow":    _pbr("LSPS_Grow_LED", (0.98, 0.96, 0.92), rough=0.30, emit=(1.0, 0.94, 0.88), emit_str=5.2),
        "lamp_glow":    _pbr("LSPS_Lamp_Warm", (0.98, 0.92, 0.78), rough=0.38, emit=(1.0, 0.90, 0.72), emit_str=2.8),
        "foliage_dk":   _pbr("LSPS_Foliage_Dark", (0.028, 0.088, 0.022), rough=0.78, spec=0.10),
        "foliage_mid":  _pbr("LSPS_Foliage_Mid", (0.052, 0.142, 0.032), rough=0.74, spec=0.10),
        "foliage_lt":   _pbr("LSPS_Foliage_Light", (0.092, 0.210, 0.044), rough=0.72, spec=0.10),
        # UV-mapped signage & lab displays
        "tex_plaque":   _tex_mat("LSPS_Tex_Plaque", "lsps_entry_plaque.png", rough=0.30, bump=0.0, use_uv=True),
        "tex_ppdl":     _tex_mat("LSPS_Tex_PPDL", "lsps_ppdl_sign.png", rough=0.35, bump=0.0, use_uv=True),
        "tex_dir":      _tex_mat("LSPS_Tex_Directory", "lsps_directory.png", rough=0.25, bump=0.0, use_uv=True),
        "tex_chart":    _tex_mat("LSPS_Tex_Chart", "lsps_ppdl_chart.png", rough=0.30, bump=0.0, use_uv=True),
        "tex_seminar":  _tex_mat("LSPS_Tex_Seminar", "lsps_seminar_screen.png", rough=0.18, bump=0.0, use_uv=True, emit_str=0.85),
        "tex_monitor":  _tex_mat("LSPS_Tex_Monitor", "lsps_lab_monitor.png", rough=0.18, bump=0.0, use_uv=True, emit_str=0.70),
        "tex_vault":    _tex_mat("LSPS_Tex_Vault", "lsps_vault_panel.png", rough=0.20, bump=0.0, use_uv=True, emit_str=0.65),
        "tex_safety":   _tex_mat("LSPS_Tex_Safety", "lsps_safety_poster.png", rough=0.35, bump=0.0, use_uv=True),
        "tex_exit":     _tex_mat("LSPS_Tex_Exit", "lsps_exit_sign.png", rough=0.25, bump=0.0, use_uv=True, emit_str=1.20),
        "tex_art":      _tex_mat("LSPS_Tex_Art", "lsps_ag_art.png", rough=0.35, bump=0.0, use_uv=True),
        "tex_wb":       _tex_mat("LSPS_Tex_Whiteboard", "lsps_whiteboard.png", rough=0.22, bump=0.0, use_uv=True),
        "tex_dry_proto":_tex_mat("LSPS_Tex_DryingProto", "lsps_drying_protocol.png", rough=0.30, bump=0.0, use_uv=True),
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

    def cyl_z(self, cx, cy, z0, z1, r0, r1, segs=16, mk="galv", cap_b=True, cap_t=True):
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
            mk_l = mk_out if abs(sa - s0) < 1e-3 else mk_jamb
            mk_r = mk_out if abs(sb - s1) < 1e-3 else mk_jamb
            if "-Z" not in skip_caps: self.quad(p[3], p[2], p[1], p[0], mk_jamb)
            if "+Z" not in skip_caps: self.quad(p[4], p[5], p[6], p[7], mk_jamb)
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

    def art_panel(self, fr, s0, s1, d0, d1, z0, z1, face_dir, mk_art, mk_frame="charcoal"):
        self.fbox(fr, s0, s1, d0, d1, z0, z1, mk_frame)
        uv01 = [(0, 0), (1, 0), (1, 1), (0, 1)]; pad = 0.035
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

def add_area_light(name, col, root, x, y, z, sx, sy, energy, color=(0.98, 0.99, 1.0), rot_z_deg=ANG_DEG):
    ld = bpy.data.lights.new(name, type="AREA")
    ld.shape = "RECTANGLE"; ld.size = sx; ld.size_y = sy
    ld.energy = energy; ld.color = color
    obj = bpy.data.objects.new(name, ld)
    obj.location = (x, y, z); obj.rotation_euler = (0.0, 0.0, math.radians(rot_z_deg))
    obj.visible_camera = False; obj.visible_glossy = False; obj.visible_transmission = False; obj.visible_shadow = False
    col.objects.link(obj); obj.parent = root
    return obj
