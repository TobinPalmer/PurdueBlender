import json, math, os
import bpy, bmesh
from mathutils import Vector

BID = "massing_house_301841330_f58ae87"
ROOT_DIR = r"C:\Users\Tobin\Documents\Blender\PurdueMap"
SRC_DIR = os.path.join(ROOT_DIR, "audit", BID, "second_pass", "sources")
TEX_DIR = os.path.join(ROOT_DIR, "audit", BID, "second_pass", "textures")

with open(os.path.join(SRC_DIR, "sn_fid758_frame.json")) as _f:
    FRAME = json.load(_f)

CX, CY = FRAME["cx"], FRAME["cy"]
UX, UY = FRAME["ux"], FRAME["uy"]
VX, VY = FRAME["vx"], FRAME["vy"]
THETA_DEG = FRAME["theta_deg"]
RING_UV = [tuple(p) for p in FRAME["ring_uv"]]

def uvz_to_world(u, v, z):
    return Vector((CX + u * UX + v * VX, CY + u * UY + v * VY, z))

def world_to_uv(x, y):
    dx, dy = x - CX, y - CY
    return (dx * UX + dy * UY, dx * VX + dy * VY)

def _pbr(name, col, rough=0.55, metal=0.0, coat=0.0, emit=None, emit_str=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (*col, 1.0)
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metal
    if coat > 0.0 and "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = coat
    if emit is not None:
        bsdf.inputs["Emission Color"].default_value = (*emit, 1.0)
        bsdf.inputs["Emission Strength"].default_value = emit_str
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m

def _tex_mat(name, fname, scale=1.0, rough=0.65, bump=0.12, use_uv=False, use_alpha=False, box_blend=0.15):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = rough
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (scale, scale, scale)
    ti = nt.nodes.new("ShaderNodeTexImage")
    img = bpy.data.images.load(os.path.join(TEX_DIR, fname), check_existing=True)
    img.pack()
    ti.image = img
    if use_uv:
        ti.extension = "CLIP"
        nt.links.new(tc.outputs["UV"], ti.inputs["Vector"])
    else:
        ti.projection = "BOX"
        ti.projection_blend = box_blend
        nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
        nt.links.new(mp.outputs["Vector"], ti.inputs["Vector"])
    nt.links.new(ti.outputs["Color"], bsdf.inputs["Base Color"])
    if use_alpha:
        nt.links.new(ti.outputs["Alpha"], bsdf.inputs["Alpha"])
    if bump > 0.0:
        bp = nt.nodes.new("ShaderNodeBump")
        bp.inputs["Strength"].default_value = bump
        bp.inputs["Distance"].default_value = 0.015
        nt.links.new(ti.outputs["Color"], bp.inputs["Height"])
        nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m

def _arch_glass(name, frosted=False):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    geom = nt.nodes.new("ShaderNodeNewGeometry")
    trans = nt.nodes.new("ShaderNodeBsdfTransparent")
    trans.inputs["Color"].default_value = (0.94, 0.96, 0.98, 1.0)
    mix = nt.nodes.new("ShaderNodeMixShader")
    if frosted:
        fro = nt.nodes.new("ShaderNodeBsdfPrincipled")
        fro.inputs["Base Color"].default_value = (0.86, 0.90, 0.92, 1.0)
        fro.inputs["Roughness"].default_value = 0.52
        if "Transmission Weight" in fro.inputs:
            fro.inputs["Transmission Weight"].default_value = 0.55
        lp = nt.nodes.new("ShaderNodeLightPath")
        nt.links.new(lp.outputs["Is Shadow Ray"], mix.inputs["Fac"])
        nt.links.new(fro.outputs["BSDF"], mix.inputs[1])
        nt.links.new(trans.outputs["BSDF"], mix.inputs[2])
    else:
        gl = nt.nodes.new("ShaderNodeBsdfGlossy")
        gl.inputs["Color"].default_value = (0.76, 0.84, 0.90, 1.0)
        gl.inputs["Roughness"].default_value = 0.04
        lp = nt.nodes.new("ShaderNodeLightPath")
        fres = nt.nodes.new("ShaderNodeFresnel")
        fres.inputs["IOR"].default_value = 1.48
        math_m = nt.nodes.new("ShaderNodeMath"); math_m.operation = "MULTIPLY"
        math_m.inputs[1].default_value = 0.24
        nt.links.new(fres.outputs["Fac"], math_m.inputs[0])
        mix_front = nt.nodes.new("ShaderNodeMixShader")
        nt.links.new(math_m.outputs["Value"], mix_front.inputs["Fac"])
        nt.links.new(trans.outputs["BSDF"], mix_front.inputs[1])
        nt.links.new(gl.outputs["BSDF"], mix_front.inputs[2])
        # Shadow rays always transparent so daylight streams cleanly indoors!
        mix_sh = nt.nodes.new("ShaderNodeMixShader")
        nt.links.new(lp.outputs["Is Shadow Ray"], mix_sh.inputs["Fac"])
        nt.links.new(mix_front.outputs["Shader"], mix_sh.inputs[1])
        nt.links.new(trans.outputs["BSDF"], mix_sh.inputs[2])
        nt.links.new(geom.outputs["Backfacing"], mix.inputs["Fac"])
        nt.links.new(mix_sh.outputs["Shader"], mix.inputs[1])
        nt.links.new(trans.outputs["BSDF"], mix.inputs[2])
    nt.links.new(mix.outputs["Shader"], out.inputs["Surface"])
    return m

def make_materials():
    mats = {
        "brick":       _tex_mat("SN_Red_Brick", "sn_brick_red.png", scale=0.45, rough=0.78, bump=0.16),
        "limestone":   _tex_mat("SN_Limestone_Ashlar", "sn_limestone_plinth.png", scale=0.38, rough=0.80, bump=0.14),
        "stone_trim":  _pbr("SN_Limestone_Trim", (0.72, 0.70, 0.65), rough=0.72),
        "slate":       _tex_mat("SN_Charcoal_Shingle", "sn_slate_shingle.png", scale=0.48, rough=0.74, bump=0.16),
        "white_trim":  _pbr("SN_White_Trim", (0.86, 0.86, 0.84), rough=0.42),
        "sash_white":  _pbr("SN_Window_Sash", (0.88, 0.88, 0.86), rough=0.35),
        "bronze":      _pbr("SN_Dark_Bronze", (0.09, 0.09, 0.10), rough=0.36, metal=0.65),
        "iron":        _pbr("SN_Wrought_Iron", (0.05, 0.05, 0.06), rough=0.38, metal=0.75),
        "concrete":    _pbr("SN_Concrete", (0.56, 0.55, 0.53), rough=0.85),
        "asphalt":     _pbr("SN_Asphalt", (0.14, 0.14, 0.15), rough=0.90),
        "glass":       _arch_glass("SN_Arch_Glass", frosted=False),
        "glass_frost": _arch_glass("SN_Frosted_Glass", frosted=True),
        # Interior architectural & 2022 Beta Zeta finishes
        "plaster":     _pbr("SN_Int_White_Wall", (0.86, 0.85, 0.83), rough=0.78),
        "ceiling":     _pbr("SN_Int_Ceiling", (0.90, 0.89, 0.87), rough=0.82),
        "charcoal":    _pbr("SN_Charcoal_Wainscot", (0.14, 0.16, 0.19), rough=0.52),
        "navy_wall":   _pbr("SN_Navy_Wall", (0.07, 0.11, 0.18), rough=0.58),
        "lvt_floor":   _tex_mat("SN_LVT_Plank", "sn_lvt_plank.png", scale=0.42, rough=0.42, bump=0.05),
        "walnut_flr":  _tex_mat("SN_Walnut_Plank", "sn_walnut_plank.png", scale=0.42, rough=0.38, bump=0.05),
        "bath_wall":   _tex_mat("SN_Bath_Wall_Tile", "sn_bath_wall_tile.png", scale=0.48, rough=0.22, bump=0.06),
        "bath_floor":  _tex_mat("SN_Bath_Floor_Geo", "sn_bath_floor_geo.png", scale=0.62, rough=0.34, bump=0.04),
        "quarry_tile": _tex_mat("SN_Quarry_Tile", "sn_quarry_tile.png", scale=0.55, rough=0.52, bump=0.08),
        "subway_tile": _tex_mat("SN_Subway_Tile", "sn_subway_tile.png", scale=0.72, rough=0.18, bump=0.06),
        # Furniture, metals & botanicals
        "oak_trim":    _pbr("SN_Oak_Wood", (0.44, 0.28, 0.15), rough=0.42),
        "walnut":      _pbr("SN_Walnut_Wood", (0.20, 0.11, 0.06), rough=0.36),
        "oak_door":    _pbr("SN_Oak_Door", (0.28, 0.16, 0.08), rough=0.38),
        "sn_gold":     _pbr("SN_Gold_Accent", (0.78, 0.58, 0.16), rough=0.30, metal=0.72),
        "sn_black":    _pbr("SN_Black_Fabric", (0.06, 0.06, 0.07), rough=0.75),
        "sn_navy":     _pbr("SN_Navy_Fabric", (0.09, 0.15, 0.28), rough=0.78),
        "leather":     _pbr("SN_Cognac_Leather", (0.36, 0.16, 0.07), rough=0.36, coat=0.25),
        "linen":       _pbr("SN_Crisp_Linen", (0.88, 0.87, 0.84), rough=0.84),
        "rug_navy":    _pbr("SN_Area_Rug", (0.12, 0.16, 0.24), rough=0.92),
        "rug_gold":    _pbr("SN_Area_Rug_Warm", (0.30, 0.23, 0.10), rough=0.92),
        "porcelain":   _pbr("SN_Porcelain", (0.92, 0.92, 0.90), rough=0.10, coat=0.4),
        "granite":     _pbr("SN_Granite_Top", (0.18, 0.19, 0.21), rough=0.22, coat=0.3),
        "stainless":   _pbr("SN_Stainless", (0.62, 0.65, 0.68), rough=0.22, metal=0.95),
        "chrome":      _pbr("SN_Chrome", (0.86, 0.88, 0.90), rough=0.08, metal=0.98),
        "brass":       _pbr("SN_Brass", (0.78, 0.58, 0.20), rough=0.22, metal=0.94),
        "mirror":      _pbr("SN_Mirror", (0.94, 0.96, 0.98), rough=0.015, metal=1.0),
        "black_mat":   _pbr("SN_Matte_Black", (0.04, 0.04, 0.05), rough=0.45),
        "kart_red":    _pbr("SN_Kart_Red", (0.36, 0.018, 0.015), rough=0.16, metal=0.15, coat=0.85),
        "billiard":    _pbr("SN_Billiard_Felt", (0.06, 0.28, 0.16), rough=0.88),
        "banker_grn":  _pbr("SN_Banker_Glass", (0.015, 0.18, 0.06), rough=0.12, coat=0.60, emit=(0.04, 0.28, 0.09), emit_str=0.45),
        "book_red":    _pbr("SN_Book_Red", (0.46, 0.08, 0.07), rough=0.68),
        "book_gold":   _pbr("SN_Book_Gold", (0.72, 0.54, 0.14), rough=0.62),
        "book_green":  _pbr("SN_Book_Green", (0.08, 0.28, 0.14), rough=0.68),
        "lamp_glow":   _pbr("SN_Lamp_Shade", (0.96, 0.91, 0.80), rough=0.45, emit=(1.0, 0.88, 0.66), emit_str=2.2),
        "fire_glow":   _pbr("SN_Fire_Ember", (0.95, 0.32, 0.04), rough=0.50, emit=(1.0, 0.28, 0.03), emit_str=4.5),
        "screen_glow": _pbr("SN_Laptop_Screen", (0.78, 0.86, 0.96), rough=0.18, emit=(0.68, 0.80, 0.96), emit_str=1.3),
        "foliage_dk":  _pbr("SN_Foliage_Dark", (0.045, 0.115, 0.038), rough=0.72),
        "foliage_mid": _pbr("SN_Foliage_Mid", (0.075, 0.165, 0.048), rough=0.68),
        "foliage_lt":  _pbr("SN_Foliage_Light", (0.115, 0.220, 0.062), rough=0.64),
        # UV-mapped TrueType signage & artwork
        "tex_1301":    _tex_mat("SN_Tex_1301", "sn_1301_plaque.png", rough=0.35, bump=0.0, use_uv=True),
        "tex_bench":   _tex_mat("SN_Tex_Bench", "sn_bench_letters.png", rough=0.45, bump=0.0, use_uv=True),
        "tex_corner":  _tex_mat("SN_Tex_Cornerstone", "sn_cornerstone.png", rough=0.75, bump=0.04, use_uv=True),
        "tex_monument":_tex_mat("SN_Tex_Monument", "sn_monument_sign.png", rough=0.72, bump=0.04, use_uv=True),
        "tex_mono":    _tex_mat("SN_Tex_Floor_Mono", "sn_floor_monogram.png", rough=0.40, bump=0.0, use_uv=True, use_alpha=True),
        "tex_crest":   _tex_mat("SN_Tex_Crest", "sn_coat_of_arms.png", rough=0.32, bump=0.0, use_uv=True),
        "tex_comp":    _tex_mat("SN_Tex_Composite", "sn_composite_wall.png", rough=0.28, bump=0.0, use_uv=True),
        "tex_mural":   _tex_mat("SN_Tex_Bum_Mural", "sn_bum_room_mural.png", rough=0.45, bump=0.0, use_uv=True),
        "tex_donor":   _tex_mat("SN_Tex_Donor", "sn_donor_plaque.png", rough=0.30, bump=0.0, use_uv=True),
        "tex_purdue":  _tex_mat("SN_Tex_Purdue", "sn_purdue_art.png", rough=0.35, bump=0.0, use_uv=True),
        "tex_wb":      _tex_mat("SN_Tex_Whiteboard", "sn_whiteboard.png", rough=0.20, bump=0.0, use_uv=True),
        "tex_gp":      _tex_mat("SN_Tex_GP_Banner", "sn_gp_banner.png", rough=0.38, bump=0.0, use_uv=True),
        "tex_sheet":   _tex_mat("SN_Tex_Sheet_Music", "sn_sheet_music.png", rough=0.65, bump=0.0, use_uv=True),
        "tex_laptop":  _tex_mat("SN_Tex_Laptop_UI", "sn_laptop_ui.png", rough=0.18, bump=0.0, use_uv=True),
    }
    # Subtle self-illumination on laptop UI screens so Purdue Brightspace glows softly in 3F Study Room & suites!
    lt_nt = mats["tex_laptop"].node_tree
    lt_tex = next(n for n in lt_nt.nodes if n.type == "TEX_IMAGE")
    lt_bsdf = next(n for n in lt_nt.nodes if n.type == "BSDF_PRINCIPLED")
    lt_nt.links.new(lt_tex.outputs["Color"], lt_bsdf.inputs["Emission Color"])
    lt_bsdf.inputs["Emission Strength"].default_value = 0.55
    return mats

class MeshBuilder:
    def __init__(self, name, mats):
        self.name = name; self.mats = mats
        self.bm = bmesh.new()
        self.uv_layer = self.bm.loops.layers.uv.new("UVMap")
        self.mat_list = []; self.mat_idx = {}

    def _mi(self, mk):
        if mk not in self.mat_idx:
            self.mat_idx[mk] = len(self.mat_list)
            self.mat_list.append(self.mats[mk])
        return self.mat_idx[mk]

    def quad(self, p0, p1, p2, p3, mk, uvs=None):
        vs = [self.bm.verts.new(uvz_to_world(*p)) for p in (p0, p1, p2, p3)]
        f = self.bm.faces.new(vs)
        f.material_index = self._mi(mk)
        if uvs:
            for lp, uv in zip(f.loops, uvs):
                lp[self.uv_layer].uv = uv
        return f

    def poly(self, pts, mk, uvs=None):
        vs = [self.bm.verts.new(uvz_to_world(*p)) for p in pts]
        f = self.bm.faces.new(vs)
        f.material_index = self._mi(mk)
        if uvs:
            for lp, uv in zip(f.loops, uvs):
                lp[self.uv_layer].uv = uv
        return f

    def box(self, u0, u1, v0, v1, z0, z1, mk, skip=()):
        if u1 < u0: u0, u1 = u1, u0
        if v1 < v0: v0, v1 = v1, v0
        if z1 < z0: z0, z1 = z1, z0
        if (u1 - u0) < 1e-5 or (v1 - v0) < 1e-5 or (z1 - z0) < 1e-5:
            return
        p = [
            (u0, v0, z0), (u1, v0, z0), (u1, v1, z0), (u0, v1, z0),
            (u0, v0, z1), (u1, v0, z1), (u1, v1, z1), (u0, v1, z1),
        ]
        faces = [
            ("-Z", (p[3], p[2], p[1], p[0])), ("+Z", (p[4], p[5], p[6], p[7])),
            ("-V", (p[0], p[1], p[5], p[4])), ("+V", (p[2], p[3], p[7], p[6])),
            ("-U", (p[3], p[0], p[4], p[7])), ("+U", (p[1], p[2], p[6], p[5])),
        ]
        for tag, q in faces:
            if tag not in skip:
                self.quad(*q, mk)

    def prism_uv(self, pts_uv, z0, z1, mk, skip_b=False, skip_t=False):
        area = sum(pts_uv[i][0] * pts_uv[(i + 1) % len(pts_uv)][1] - pts_uv[(i + 1) % len(pts_uv)][0] * pts_uv[i][1] for i in range(len(pts_uv)))
        pts = list(pts_uv) if area >= 0 else list(reversed(pts_uv))
        n = len(pts)
        if not skip_b:
            self.poly([(u, v, z0) for u, v in reversed(pts)], mk)
        if not skip_t:
            self.poly([(u, v, z1) for u, v in pts], mk)
        for i in range(n):
            u0, v0 = pts[i]; u1, v1 = pts[(i + 1) % n]
            self.quad((u0, v0, z0), (u1, v1, z0), (u1, v1, z1), (u0, v0, z1), mk)

    def cyl_z(self, cu, cv, z0, z1, r0, r1, segs=12, mk="bronze", cap_b=True, cap_t=True):
        b = []; t = []
        for i in range(segs):
            a = 2.0 * math.pi * i / segs
            ca, sa = math.cos(a), math.sin(a)
            b.append((cu + r0 * ca, cv + r0 * sa, z0))
            t.append((cu + r1 * ca, cv + r1 * sa, z1))
        for i in range(segs):
            j = (i + 1) % segs
            self.quad(b[i], b[j], t[j], t[i], mk)
        if cap_b and r0 > 1e-4:
            self.poly(list(reversed(b)), mk)
        if cap_t and r1 > 1e-4:
            self.poly(t, mk)

    def cyl_axis(self, p0, p1, rad, mk, segs=10, cap=True):
        v0 = Vector(p0); v1 = Vector(p1); dv = v1 - v0
        if dv.length < 1e-5:
            return
        ax = dv.normalized()
        ref = Vector((0, 0, 1)) if abs(ax.z) < 0.9 else Vector((1, 0, 0))
        b1 = ax.cross(ref).normalized(); b2 = ax.cross(b1).normalized()
        r0 = []; r1 = []
        for i in range(segs):
            a = 2.0 * math.pi * i / segs
            off = (b1 * math.cos(a) + b2 * math.sin(a)) * rad
            r0.append(tuple(v0 + off)); r1.append(tuple(v1 + off))
        for i in range(segs):
            j = (i + 1) % segs
            self.quad(r0[i], r0[j], r1[j], r1[i], mk)
        if cap:
            self.poly(list(reversed(r0)), mk)
            self.poly(r1, mk)

    def uv_sphere(self, cu, cv, cz, rad, mk, segs=16, rings=10):
        ring_pts = []
        for r in range(1, rings):
            phi = -0.5 * math.pi + math.pi * r / rings
            cp, sp = math.cos(phi), math.sin(phi)
            ring_pts.append([(cu + rad * cp * math.cos(2 * math.pi * s / segs),
                              cv + rad * cp * math.sin(2 * math.pi * s / segs),
                              cz + rad * sp) for s in range(segs)])
        bot = (cu, cv, cz - rad); top = (cu, cv, cz + rad)
        for s in range(segs):
            s1 = (s + 1) % segs
            self.poly([bot, ring_pts[0][s1], ring_pts[0][s]], mk)
            self.poly([ring_pts[-1][s], ring_pts[-1][s1], top], mk)
        for r in range(len(ring_pts) - 1):
            for s in range(segs):
                s1 = (s + 1) % segs
                self.quad(ring_pts[r][s], ring_pts[r][s1], ring_pts[r + 1][s1], ring_pts[r + 1][s], mk)

    def wall_with_holes(self, axis, c_min, thick, s0, s1, z0, z1, holes, mk_out, mk_in, out_side="-", mk_jamb=None):
        c_max = c_min + thick
        if mk_jamb is None:
            mk_jamb = mk_out
        def pt(c, s, z):
            return (c, s, z) if axis == "U" else (s, c, z)
        def emit_strip(sa, sb, za, zb):
            if sb - sa < 1e-4 or zb - za < 1e-4:
                return
            mk_neg = mk_out if out_side == "-" else mk_in
            mk_pos = mk_in if out_side == "-" else mk_out
            if axis == "U":
                self.quad(pt(c_min, sb, za), pt(c_min, sa, za), pt(c_min, sa, zb), pt(c_min, sb, zb), mk_neg)
                self.quad(pt(c_max, sa, za), pt(c_max, sb, za), pt(c_max, sb, zb), pt(c_max, sa, zb), mk_pos)
            else:
                self.quad(pt(c_min, sa, za), pt(c_min, sb, za), pt(c_min, sb, zb), pt(c_min, sa, zb), mk_neg)
                self.quad(pt(c_max, sb, za), pt(c_max, sa, za), pt(c_max, sa, zb), pt(c_max, sb, zb), mk_pos)
        holes = sorted(holes, key=lambda h: h[0])
        cur = s0
        for hs0, hs1, hz0, hz1 in holes:
            if hs0 > cur + 1e-4:
                emit_strip(cur, hs0, z0, z1)
            if hz0 > z0 + 1e-4:
                emit_strip(hs0, hs1, z0, hz0)
            if z1 > hz1 + 1e-4:
                emit_strip(hs0, hs1, hz1, z1)
            if axis == "U":
                if hz0 > z0 + 1e-4:
                    self.quad(pt(c_min, hs0, hz0), pt(c_max, hs0, hz0), pt(c_max, hs1, hz0), pt(c_min, hs1, hz0), mk_jamb)
                if z1 > hz1 + 1e-4:
                    self.quad(pt(c_min, hs1, hz1), pt(c_max, hs1, hz1), pt(c_max, hs0, hz1), pt(c_min, hs0, hz1), mk_jamb)
                self.quad(pt(c_min, hs0, hz0), pt(c_min, hs0, hz1), pt(c_max, hs0, hz1), pt(c_max, hs0, hz0), mk_jamb)
                self.quad(pt(c_max, hs1, hz0), pt(c_max, hs1, hz1), pt(c_min, hs1, hz1), pt(c_min, hs1, hz0), mk_jamb)
            else:
                if hz0 > z0 + 1e-4:
                    self.quad(pt(c_min, hs1, hz0), pt(c_max, hs1, hz0), pt(c_max, hs0, hz0), pt(c_min, hs0, hz0), mk_jamb)
                if z1 > hz1 + 1e-4:
                    self.quad(pt(c_min, hs0, hz1), pt(c_max, hs0, hz1), pt(c_max, hs1, hz1), pt(c_min, hs1, hz1), mk_jamb)
                self.quad(pt(c_max, hs0, hz0), pt(c_max, hs0, hz1), pt(c_min, hs0, hz1), pt(c_min, hs0, hz0), mk_jamb)
                self.quad(pt(c_min, hs1, hz0), pt(c_min, hs1, hz1), pt(c_max, hs1, hz1), pt(c_max, hs1, hz0), mk_jamb)
            cur = max(cur, hs1)
        if s1 > cur + 1e-4:
            emit_strip(cur, s1, z0, z1)
        mk_end = mk_in
        if axis == "U":
            self.quad(pt(c_min, s0, z0), pt(c_max, s0, z0), pt(c_max, s0, z1), pt(c_min, s0, z1), mk_end)
            self.quad(pt(c_max, s1, z0), pt(c_min, s1, z0), pt(c_min, s1, z1), pt(c_max, s1, z1), mk_end)
        else:
            self.quad(pt(c_max, s0, z0), pt(c_min, s0, z0), pt(c_min, s0, z1), pt(c_max, s0, z1), mk_end)
            self.quad(pt(c_min, s1, z0), pt(c_max, s1, z0), pt(c_max, s1, z1), pt(c_min, s1, z1), mk_end)

    def art_panel(self, u0, u1, v0, v1, z0, z1, face_dir, tex_mk, frame_mk="walnut"):
        self.box(u0, u1, v0, v1, z0, z1, frame_mk)
        uv01 = [(0, 0), (1, 0), (1, 1), (0, 1)]
        m = 0.04; eps = 0.004
        if face_dir == "E":
            self.quad((u1 + eps, v0 + m, z0 + m), (u1 + eps, v1 - m, z0 + m), (u1 + eps, v1 - m, z1 - m), (u1 + eps, v0 + m, z1 - m), tex_mk, uvs=uv01)
        elif face_dir == "W":
            self.quad((u0 - eps, v1 - m, z0 + m), (u0 - eps, v0 + m, z0 + m), (u0 - eps, v0 + m, z1 - m), (u0 - eps, v1 - m, z1 - m), tex_mk, uvs=uv01)
        elif face_dir == "N":
            self.quad((u1 - m, v1 + eps, z0 + m), (u0 + m, v1 + eps, z0 + m), (u0 + m, v1 + eps, z1 - m), (u1 - m, v1 + eps, z1 - m), tex_mk, uvs=uv01)
        elif face_dir == "S":
            self.quad((u0 + m, v0 - eps, z0 + m), (u1 - m, v0 - eps, z0 + m), (u1 - m, v0 - eps, z1 - m), (u0 + m, v0 - eps, z1 - m), tex_mk, uvs=uv01)

    def to_object(self, col, parent, recalc=False):
        if recalc:
            bmesh.ops.recalc_face_normals(self.bm, faces=self.bm.faces)
        me = bpy.data.meshes.new(self.name)
        self.bm.to_mesh(me); self.bm.free()
        for m in self.mat_list:
            me.materials.append(m)
        obj = bpy.data.objects.new(self.name, me)
        col.objects.link(obj)
        obj.parent = parent
        return obj

def add_area_light(name, col, parent, u, v, z, sx, sy, energy, color=(1.0, 0.94, 0.85), rot_x=0.0):
    ld = bpy.data.lights.new(name, type="AREA")
    ld.shape = "RECTANGLE"
    ld.size = sx; ld.size_y = sy
    ld.energy = energy; ld.color = color
    lo = bpy.data.objects.new(name, ld)
    lo.location = uvz_to_world(u, v, z)
    lo.rotation_euler = (rot_x, 0.0, math.radians(THETA_DEG))
    lo.visible_camera = False
    lo.visible_glossy = False
    lo.visible_transmission = False
    col.objects.link(lo)
    lo.parent = parent
    return lo
