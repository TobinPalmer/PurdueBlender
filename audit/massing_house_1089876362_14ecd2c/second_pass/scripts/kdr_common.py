import json, math, os
import bpy, bmesh
from mathutils import Vector

BID = "massing_house_1089876362_14ecd2c"
ROOT_DIR = r"C:\Users\Tobin\Documents\Blender\PurdueMap"
TEX_DIR = os.path.join(ROOT_DIR, "audit", BID, "second_pass", "textures")
SRC_DIR = os.path.join(ROOT_DIR, "audit", BID, "second_pass", "sources")

# Exact Purdue GIS FID 801 orthonormal frame (from kdr_fid801_frame.json)
with open(os.path.join(SRC_DIR, "kdr_fid801_frame.json")) as _f:
    _G = json.load(_f)

CX, CY = _G["cx"], _G["cy"]
UX, UY = _G["ux"], _G["uy"]
VX, VY = _G["vx"], _G["vy"]
THETA_DEG = _G["theta_deg"]
RING_XY = [tuple(p) for p in _G["ring_xy"]]
RING_UV = [tuple(p) for p in _G["ring_uv"]]

def uvz_to_world(u, v, z):
    return (CX + u * UX + v * VX, CY + u * UY + v * VY, z)

def world_to_uv(x, y):
    dx, dy = x - CX, y - CY
    return (dx * UX + dy * UY, dx * VX + dy * VY)

def _load_tex(fname):
    p = os.path.join(TEX_DIR, fname)
    img = bpy.data.images.load(p, check_existing=True)
    img.pack()
    return img

def _pbr(name, color, rough=0.55, metal=0.0, tex=None, bump=0.0, tile=(1.0, 1.0), emit=None, emit_str=0.0, use_alpha=False):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metal
    if tex:
        tc = nt.nodes.new("ShaderNodeTexCoord")
        mp = nt.nodes.new("ShaderNodeMapping")
        mp.inputs["Scale"].default_value = (tile[0], tile[1], 1.0)
        ti = nt.nodes.new("ShaderNodeTexImage")
        ti.image = _load_tex(tex)
        nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])
        nt.links.new(mp.outputs["Vector"], ti.inputs["Vector"])
        nt.links.new(ti.outputs["Color"], bsdf.inputs["Base Color"])
        if use_alpha:
            nt.links.new(ti.outputs["Alpha"], bsdf.inputs["Alpha"])
        if bump > 0.0:
            bp = nt.nodes.new("ShaderNodeBump")
            bp.inputs["Strength"].default_value = bump
            bp.inputs["Distance"].default_value = 0.025
            nt.links.new(ti.outputs["Color"], bp.inputs["Height"])
            nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
    if emit and emit_str > 0.0:
        bsdf.inputs["Emission Color"].default_value = (*emit, 1.0)
        bsdf.inputs["Emission Strength"].default_value = emit_str
    return m

def _glass_arch(name, frosted=False):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    geom = nt.nodes.new("ShaderNodeNewGeometry")
    mix_bf = nt.nodes.new("ShaderNodeMixShader")
    transp = nt.nodes.new("ShaderNodeBsdfTransparent")
    transp.inputs["Color"].default_value = (0.94, 0.96, 0.98, 1.0)
    if frosted:
        # Acid-etched frosted privacy glass on BOTH exterior & interior faces!
        fro = nt.nodes.new("ShaderNodeBsdfPrincipled")
        fro.inputs["Base Color"].default_value = (0.86, 0.90, 0.93, 1.0)
        fro.inputs["Roughness"].default_value = 0.45
        fro.inputs["Transmission Weight"].default_value = 0.48
        fro.inputs["Alpha"].default_value = 0.86
        nt.links.new(fro.outputs["BSDF"], out.inputs["Surface"])
        return m
    else:
        gloss = nt.nodes.new("ShaderNodeBsdfGlossy")
        gloss.inputs["Color"].default_value = (0.78, 0.86, 0.94, 1.0)
        gloss.inputs["Roughness"].default_value = 0.04
        lw = nt.nodes.new("ShaderNodeLayerWeight")
        lw.inputs["Blend"].default_value = 0.16
        mix_f = nt.nodes.new("ShaderNodeMixShader")
        nt.links.new(lw.outputs["Fresnel"], mix_f.inputs["Fac"])
        nt.links.new(transp.outputs["BSDF"], mix_f.inputs[1])
        nt.links.new(gloss.outputs["BSDF"], mix_f.inputs[2])
        nt.links.new(geom.outputs["Backfacing"], mix_bf.inputs["Fac"])
        nt.links.new(mix_f.outputs["Shader"], mix_bf.inputs[1])
        nt.links.new(transp.outputs["BSDF"], mix_bf.inputs[2])
    nt.links.new(mix_bf.outputs["Shader"], out.inputs["Surface"])
    return m

def create_materials():
    M = {}
    # Exterior primary architectural palette (AgX-calibrated to 2023-07 GSV)
    M["limestone"]   = _pbr("KDR_Limestone_Ashlar", (0.38, 0.35, 0.30), 0.78, 0.0, "kdr_limestone_ashlar.png", bump=0.26, tile=(0.22, 0.22))
    M["stone_trim"]  = _pbr("KDR_Limestone_Trim", (0.34, 0.31, 0.26), 0.72, 0.0)
    M["stucco"]      = _pbr("KDR_Stucco_Cream", (0.64, 0.62, 0.56), 0.84, 0.0, "kdr_stucco_cream.png", bump=0.12, tile=(0.35, 0.35))
    M["timber"]      = _pbr("KDR_Tudor_Timber", (0.018, 0.014, 0.012), 0.68, 0.0)
    M["slate"]       = _pbr("KDR_Slate_Roof", (0.045, 0.048, 0.055), 0.66, 0.0, "kdr_slate_roof.png", bump=0.30, tile=(0.45, 0.45))
    M["epdm"]        = _pbr("KDR_Crown_EPDM", (0.038, 0.040, 0.045), 0.82, 0.0)
    M["bronze"]      = _pbr("KDR_Dark_Bronze", (0.022, 0.020, 0.018), 0.38, 0.68)
    M["oak_door"]    = _pbr("KDR_Oak_Door", (0.062, 0.032, 0.018), 0.42, 0.0)
    M["concrete"]    = _pbr("KDR_Concrete_Walk", (0.36, 0.35, 0.32), 0.86, 0.0)
    M["kdr_blue"]    = _pbr("KDR_Middlebury_Blue", (0.025, 0.065, 0.155), 0.56, 0.0)
    M["kdr_orange"]  = _pbr("KDR_Princeton_Orange", (0.62, 0.14, 0.022), 0.46, 0.0)
    M["glass"]       = _glass_arch("KDR_Glass_Clear", frosted=False)
    M["glass_frost"] = _glass_arch("KDR_Glass_Frosted", frosted=True)
    # Exterior signage & flag textures (UV 0..1)
    M["tex_plinth"]  = _pbr("KDR_Tex_Terrace_Plinth", (1, 1, 1), 0.72, 0.0, "kdr_terrace_kdr_plinth.png", bump=0.12)
    M["tex_nw_ltr"]  = _pbr("KDR_Tex_NW_Letters", (1, 1, 1), 0.48, 0.0, "kdr_nw_turret_letters.png", use_alpha=True)
    M["tex_sw_crst"] = _pbr("KDR_Tex_SW_Crest", (1, 1, 1), 0.70, 0.0, "kdr_sw_crest_medallion.png", bump=0.15)
    M["tex_bench_l"] = _pbr("KDR_Tex_Bench_Left", (1, 1, 1), 0.56, 0.0, "kdr_bench_left_kdr.png")
    M["tex_bench_r"] = _pbr("KDR_Tex_Bench_Right", (1, 1, 1), 0.56, 0.0, "kdr_bench_right_crest.png")
    M["tex_us_flag"] = _pbr("KDR_Tex_US_Flag", (1, 1, 1), 0.75, 0.0, "kdr_us_flag.png")
    M["tex_kdr_flg"] = _pbr("KDR_Tex_KDR_Flag", (1, 1, 1), 0.75, 0.0, "kdr_chapter_flag.png")
    # Foliage
    M["foliage_dk"]  = _pbr("KDR_Foliage_Dark", (0.032, 0.095, 0.028), 0.70, 0.0)
    M["foliage_lt"]  = _pbr("KDR_Foliage_Light", (0.068, 0.165, 0.044), 0.66, 0.0)
    M["foliage_mid"] = _pbr("KDR_Foliage_Mid", (0.048, 0.128, 0.036), 0.68, 0.0)
    M["mulch"]       = _pbr("KDR_Bark_Mulch", (0.09, 0.065, 0.045), 0.90, 0.0)
    # Interior architectural finishes
    M["plaster"]     = _pbr("KDR_Int_Plaster", (0.76, 0.73, 0.66), 0.78, 0.0)
    M["ceiling"]     = _pbr("KDR_Int_Ceiling", (0.86, 0.85, 0.82), 0.82, 0.0)
    M["oak_floor"]   = _pbr("KDR_Oak_Hardwood", (0.24, 0.14, 0.072), 0.36, 0.0)
    M["oak_trim"]    = _pbr("KDR_Oak_Trim", (0.16, 0.09, 0.046), 0.42, 0.0)
    M["walnut"]      = _pbr("KDR_Walnut_Wood", (0.11, 0.058, 0.032), 0.38, 0.0)
    M["marble_lt"]   = _pbr("KDR_Marble_Cream", (0.78, 0.75, 0.68), 0.22, 0.0)
    M["marble_dk"]   = _pbr("KDR_Marble_Slate", (0.10, 0.11, 0.13), 0.24, 0.0)
    M["quarry_tile"] = _pbr("KDR_Kitchen_Quarry", (0.28, 0.14, 0.11), 0.48, 0.0, "kdr_quarry_tile.png", bump=0.14, tile=(0.80, 0.80))
    M["subway_tile"] = _pbr("KDR_Subway_Tile", (0.90, 0.90, 0.90), 0.24, 0.0, "kdr_subway_tile.png", bump=0.10, tile=(0.75, 0.75))
    M["bath_floor"]  = _pbr("KDR_Bath_Floor_Tile", (0.82, 0.82, 0.82), 0.30, 0.0, "kdr_floor_tile.png", bump=0.08, tile=(0.85, 0.85))
    M["leather"]     = _pbr("KDR_Cognac_Leather", (0.24, 0.10, 0.045), 0.42, 0.0)
    M["fabric_blue"] = _pbr("KDR_Fabric_Blue", (0.06, 0.13, 0.28), 0.82, 0.0)
    M["fabric_org"]  = _pbr("KDR_Fabric_Orange", (0.64, 0.22, 0.05), 0.80, 0.0)
    M["linen"]       = _pbr("KDR_Bed_Linen", (0.84, 0.82, 0.78), 0.84, 0.0)
    M["rug_persian"] = _pbr("KDR_Persian_Rug", (0.12, 0.018, 0.020), 0.88, 0.0)
    M["billiard"]    = _pbr("KDR_Billiard_Felt", (0.04, 0.14, 0.34), 0.86, 0.0)
    M["stainless"]   = _pbr("KDR_Stainless", (0.68, 0.70, 0.72), 0.24, 0.92)
    M["chrome"]      = _pbr("KDR_Chrome", (0.84, 0.86, 0.88), 0.08, 0.98)
    M["mirror"]      = _pbr("KDR_Mirror", (0.92, 0.94, 0.96), 0.02, 0.98)
    M["brass"]       = _pbr("KDR_Brass", (0.72, 0.54, 0.20), 0.26, 0.88)
    M["porcelain"]   = _pbr("KDR_Porcelain", (0.90, 0.90, 0.89), 0.16, 0.0)
    M["granite"]     = _pbr("KDR_Granite_Top", (0.14, 0.14, 0.15), 0.22, 0.0)
    M["black_mat"]   = _pbr("KDR_Matte_Black", (0.04, 0.04, 0.045), 0.50, 0.1)
    M["fire_glow"]   = _pbr("KDR_Fire_Glow", (1.0, 0.28, 0.03), 0.50, 0.0, emit=(1.0, 0.30, 0.03), emit_str=4.5)
    M["lamp_glow"]   = _pbr("KDR_Lamp_Glow", (1.0, 0.92, 0.76), 0.25, 0.0, emit=(1.0, 0.90, 0.72), emit_str=3.2)
    M["banker_grn"]  = _pbr("KDR_Banker_Green", (0.04, 0.38, 0.14), 0.14, 0.0, emit=(0.06, 0.42, 0.16), emit_str=0.8)
    M["screen_glow"] = _pbr("KDR_Screen_Glow", (0.68, 0.78, 0.92), 0.18, 0.0, emit=(0.55, 0.70, 0.92), emit_str=1.6)
    M["book_red"]    = _pbr("KDR_Book_Red", (0.42, 0.08, 0.07), 0.70, 0.0)
    M["book_gold"]   = _pbr("KDR_Book_Gold", (0.62, 0.46, 0.12), 0.65, 0.0)
    M["book_green"]  = _pbr("KDR_Book_Green", (0.08, 0.24, 0.12), 0.70, 0.0)
    # Interior framed art textures
    M["tex_crest"]   = _pbr("KDR_Tex_Crest_Wall", (1, 1, 1), 0.42, 0.0, "kdr_crest_shield_wall.png")
    M["tex_comp"]    = _pbr("KDR_Tex_Composite", (1, 1, 1), 0.38, 0.0, "kdr_composite_wall.png")
    M["tex_banner"]  = _pbr("KDR_Tex_Banner", (1, 1, 1), 0.78, 0.0, "kdr_banner_dining.png")
    M["tex_purdue"]  = _pbr("KDR_Tex_Purdue_Art", (1, 1, 1), 0.42, 0.0, "kdr_purdue_art.png")
    return M

class MeshBuilder:
    def __init__(self, name, mats):
        self.name = name
        self.mats = mats
        self.bm = bmesh.new()
        self.uv_layer = self.bm.loops.layers.uv.new("UVMap")
        self.mat_idx = {}
        self.mat_list = []

    def _mi(self, mk):
        if mk not in self.mat_idx:
            self.mat_idx[mk] = len(self.mat_list)
            self.mat_list.append(self.mats[mk])
        return self.mat_idx[mk]

    def quad(self, p0, p1, p2, p3, mk, uvs=None):
        vs = [self.bm.verts.new(uvz_to_world(*p)) for p in (p0, p1, p2, p3)]
        try:
            f = self.bm.faces.new(vs)
        except ValueError:
            return None
        f.material_index = self._mi(mk)
        if uvs is None:
            # Box-world metric UV so tiled stone/slate/tile never stretches!
            v0 = Vector(p0); e1 = Vector(p1) - v0; e2 = Vector(p3) - v0
            w = e1.length; h = e2.length
            uvs = [(0.0, 0.0), (w, 0.0), (w, h), (0.0, h)]
        for lp, uv in zip(f.loops, uvs):
            lp[self.uv_layer].uv = uv
        return f

    def poly(self, pts, mk, uvs=None):
        vs = [self.bm.verts.new(uvz_to_world(*p)) for p in pts]
        try:
            f = self.bm.faces.new(vs)
        except ValueError:
            return None
        f.material_index = self._mi(mk)
        if uvs:
            for lp, uv in zip(f.loops, uvs):
                lp[self.uv_layer].uv = uv
        else:
            p0 = Vector(pts[0])
            e1 = (Vector(pts[1]) - p0)
            ax1 = e1.normalized() if e1.length > 1e-6 else Vector((1, 0, 0))
            nrm = f.normal
            # Compute local basis in local uvz
            e2 = (Vector(pts[-1]) - p0)
            nl = e1.cross(e2)
            if nl.length > 1e-6:
                nl.normalize()
                ax2 = nl.cross(ax1)
            else:
                ax2 = Vector((0, 0, 1))
            for lp, p in zip(f.loops, pts):
                d = Vector(p) - p0
                lp[self.uv_layer].uv = (d.dot(ax1), d.dot(ax2))
        return f

    def box(self, u0, u1, v0, v1, z0, z1, mk, skip=()):
        if u1 < u0: u0, u1 = u1, u0
        if v1 < v0: v0, v1 = v1, v0
        if z1 < z0: z0, z1 = z1, z0
        if (u1 - u0) < 1e-5 or (v1 - v0) < 1e-5 or (z1 - z0) < 1e-5:
            return
        # Outward CCW faces
        if "S" not in skip: self.quad((u0, v0, z0), (u1, v0, z0), (u1, v0, z1), (u0, v0, z1), mk)
        if "N" not in skip: self.quad((u1, v1, z0), (u0, v1, z0), (u0, v1, z1), (u1, v1, z1), mk)
        if "W" not in skip: self.quad((u0, v1, z0), (u0, v0, z0), (u0, v0, z1), (u0, v1, z1), mk)
        if "E" not in skip: self.quad((u1, v0, z0), (u1, v1, z0), (u1, v1, z1), (u1, v0, z1), mk)
        if "B" not in skip: self.quad((u0, v1, z0), (u1, v1, z0), (u1, v0, z0), (u0, v0, z0), mk)
        if "T" not in skip: self.quad((u0, v0, z1), (u1, v0, z1), (u1, v1, z1), (u0, v1, z1), mk)

    def prism_uv(self, pts_uv, z0, z1, mk, skip_b=False, skip_t=False):
        # Ensure CCW order in UV
        area = 0.0
        n = len(pts_uv)
        for i in range(n):
            u1, v1 = pts_uv[i]; u2, v2 = pts_uv[(i + 1) % n]
            area += (u1 * v2 - u2 * v1)
        pts = list(pts_uv) if area > 0 else list(reversed(pts_uv))
        for i in range(n):
            u1, v1 = pts[i]; u2, v2 = pts[(i + 1) % n]
            self.quad((u1, v1, z0), (u2, v2, z0), (u2, v2, z1), (u1, v1, z1), mk)
        if not skip_b:
            self.poly([(u, v, z0) for u, v in reversed(pts)], mk)
        if not skip_t:
            self.poly([(u, v, z1) for u, v in pts], mk)

    def cyl_z(self, cu, cv, z0, z1, r0, r1=None, segs=16, mk="oak_trim", cap_b=True, cap_t=True):
        if r1 is None: r1 = r0
        bot = [(cu + r0 * math.cos(2 * math.pi * i / segs), cv + r0 * math.sin(2 * math.pi * i / segs), z0) for i in range(segs)]
        top = [(cu + r1 * math.cos(2 * math.pi * i / segs), cv + r1 * math.sin(2 * math.pi * i / segs), z1) for i in range(segs)]
        for i in range(segs):
            j = (i + 1) % segs
            self.quad(bot[i], bot[j], top[j], top[i], mk)
        if cap_b and r0 > 1e-5:
            self.poly(list(reversed(bot)), mk)
        if cap_t and r1 > 1e-5:
            self.poly(top, mk)

    def uv_sphere(self, cu, cv, cz, rad, mk, segs=16, rings=10):
        """Smooth UV sphere for billiard balls, finial orbs, and rounded hardware."""
        grid = []
        for r in range(1, rings):
            phi = math.pi * r / rings
            sr = rad * math.sin(phi); z = cz + rad * math.cos(phi)
            ring = [(cu + sr * math.cos(2 * math.pi * i / segs), cv + sr * math.sin(2 * math.pi * i / segs), z) for i in range(segs)]
            grid.append(ring)
        p_top = (cu, cv, cz + rad); p_bot = (cu, cv, cz - rad)
        for i in range(segs):
            j = (i + 1) % segs
            self.poly([p_top, grid[0][j], grid[0][i]], mk)
            self.poly([p_bot, grid[-1][i], grid[-1][j]], mk)
        for r in range(len(grid) - 1):
            for i in range(segs):
                j = (i + 1) % segs
                self.quad(grid[r][i], grid[r][j], grid[r + 1][j], grid[r + 1][i], mk)

    def cyl_axis(self, p0, p1, rad, mk, segs=12, cap=True):
        """Smooth cylinder along arbitrary 3D axis p0 -> p1 (for handrails, rolled sofa arms, grab bars!)."""
        v0 = Vector(p0); v1 = Vector(p1); dv = v1 - v0
        if dv.length < 1e-5:
            return
        ax = dv.normalized()
        ref = Vector((0, 0, 1)) if abs(ax.z) < 0.9 else Vector((1, 0, 0))
        b1 = ax.cross(ref).normalized(); b2 = ax.cross(b1).normalized()
        r0 = [tuple(v0 + rad * (math.cos(2 * math.pi * i / segs) * b1 + math.sin(2 * math.pi * i / segs) * b2)) for i in range(segs)]
        r1 = [tuple(v1 + rad * (math.cos(2 * math.pi * i / segs) * b1 + math.sin(2 * math.pi * i / segs) * b2)) for i in range(segs)]
        for i in range(segs):
            j = (i + 1) % segs
            self.quad(r0[i], r0[j], r1[j], r1[i], mk)
        if cap:
            self.poly(list(reversed(r0)), mk)
            self.poly(r1, mk)

    def art_panel(self, u0, u1, v0, v1, z0, z1, face_dir, tex_mk, frame_mk="walnut", f_w=0.045, dep=0.028):
        # Flush framed artwork/plaque facing E/W/N/S with ZERO SAT overlap (image face slightly proud of frame back)
        uv01 = [(0, 0), (1, 0), (1, 1), (0, 1)]
        if face_dir == "W":
            self.box(u0, u0 + dep, v0, v1, z0, z1, frame_mk)
            self.quad((u0 - 0.008, v1 - f_w, z0 + f_w), (u0 - 0.008, v0 + f_w, z0 + f_w),
                      (u0 - 0.008, v0 + f_w, z1 - f_w), (u0 - 0.008, v1 - f_w, z1 - f_w), tex_mk, uvs=uv01)
        elif face_dir == "E":
            self.box(u1 - dep, u1, v0, v1, z0, z1, frame_mk)
            self.quad((u1 + 0.008, v0 + f_w, z0 + f_w), (u1 + 0.008, v1 - f_w, z0 + f_w),
                      (u1 + 0.008, v1 - f_w, z1 - f_w), (u1 + 0.008, v0 + f_w, z1 - f_w), tex_mk, uvs=uv01)
        elif face_dir == "S":
            self.box(u0, u1, v0, v0 + dep, z0, z1, frame_mk)
            self.quad((u0 + f_w, v0 - 0.008, z0 + f_w), (u1 - f_w, v0 - 0.008, z0 + f_w),
                      (u1 - f_w, v0 - 0.008, z1 - f_w), (u0 + f_w, v0 - 0.008, z1 - f_w), tex_mk, uvs=uv01)
        elif face_dir == "N":
            self.box(u0, u1, v1 - dep, v1, z0, z1, frame_mk)
            self.quad((u1 - f_w, v1 + 0.008, z0 + f_w), (u0 + f_w, v1 + 0.008, z0 + f_w),
                      (u0 + f_w, v1 + 0.008, z1 - f_w), (u1 - f_w, v1 + 0.008, z1 - f_w), tex_mk, uvs=uv01)

    def wall_with_holes(self, axis, coord, thick, s0, s1, z0, z1, holes, mk_out, mk_in=None, out_side="-", mk_jamb=None):
        """Watertight seamless wall with rectangular openings, ZERO internal faces and ZERO SAT overlaps!
        axis='U': wall runs along V (s0..s1) with thickness along U (coord..coord+thick).
        axis='V': wall runs along U (s0..s1) with thickness along V (coord..coord+thick).
        out_side='-': exterior is at coord (West for axis='U', South for axis='V').
        out_side='+': exterior is at coord+thick (East for axis='U', North for axis='V').
        """
        if mk_in is None: mk_in = mk_out
        if mk_jamb is None: mk_jamb = mk_out
        holes = sorted(holes, key=lambda h: h[0])
        c0, c1 = coord, coord + thick
        mk_neg = mk_out if out_side == "-" else mk_in
        mk_pos = mk_in if out_side == "-" else mk_out

        def pt(c, s, z):
            return (c, s, z) if axis == "U" else (s, c, z)

        def emit_panel(sa, sb, za, zb):
            if sb - sa < 1e-4 or zb - za < 1e-4:
                return
            if axis == "U":
                # -U face (West): outward (-1,0,0) -> (c0,sb,za),(c0,sa,za),(c0,sa,zb),(c0,sb,zb)
                self.quad(pt(c0, sb, za), pt(c0, sa, za), pt(c0, sa, zb), pt(c0, sb, zb), mk_neg)
                # +U face (East): outward (+1,0,0) -> (c1,sa,za),(c1,sb,za),(c1,sb,zb),(c1,sa,zb)
                self.quad(pt(c1, sa, za), pt(c1, sb, za), pt(c1, sb, zb), pt(c1, sa, zb), mk_pos)
            else:
                # -V face (South): outward (0,-1,0) -> (sa,c0,za),(sb,c0,za),(sb,c0,zb),(sa,c0,zb)
                self.quad(pt(c0, sa, za), pt(c0, sb, za), pt(c0, sb, zb), pt(c0, sa, zb), mk_neg)
                # +V face (North): outward (0,+1,0) -> (sb,c1,za),(sa,c1,za),(sa,c1,zb),(sb,c1,zb)
                self.quad(pt(c1, sb, za), pt(c1, sa, za), pt(c1, sa, zb), pt(c1, sb, zb), mk_pos)

        cur = s0
        for hs0, hs1, hz0, hz1 in holes:
            if hs0 > cur + 1e-4:
                emit_panel(cur, hs0, z0, z1)
            if hz0 > z0 + 1e-4:
                emit_panel(hs0, hs1, z0, hz0)
            if z1 > hz1 + 1e-4:
                emit_panel(hs0, hs1, hz1, z1)
            # 4 reveal jambs inside opening (normals pointing INTO opening)
            if axis == "U":
                if hz0 > z0 + 1e-4:
                    self.quad(pt(c0, hs0, hz0), pt(c1, hs0, hz0), pt(c1, hs1, hz0), pt(c0, hs1, hz0), mk_jamb)
                if z1 > hz1 + 1e-4:
                    self.quad(pt(c0, hs1, hz1), pt(c1, hs1, hz1), pt(c1, hs0, hz1), pt(c0, hs0, hz1), mk_jamb)
                self.quad(pt(c1, hs0, hz0), pt(c0, hs0, hz0), pt(c0, hs0, hz1), pt(c1, hs0, hz1), mk_jamb)
                self.quad(pt(c0, hs1, hz0), pt(c1, hs1, hz0), pt(c1, hs1, hz1), pt(c0, hs1, hz1), mk_jamb)
            else:
                if hz0 > z0 + 1e-4:
                    self.quad(pt(c0, hs0, hz0), pt(c0, hs1, hz0), pt(c1, hs1, hz0), pt(c1, hs0, hz0), mk_jamb)
                if z1 > hz1 + 1e-4:
                    self.quad(pt(c1, hs0, hz1), pt(c1, hs1, hz1), pt(c0, hs1, hz1), pt(c0, hs0, hz1), mk_jamb)
                self.quad(pt(c0, hs0, hz0), pt(c1, hs0, hz0), pt(c1, hs0, hz1), pt(c0, hs0, hz1), mk_jamb)
                self.quad(pt(c1, hs1, hz0), pt(c0, hs1, hz0), pt(c0, hs1, hz1), pt(c1, hs1, hz1), mk_jamb)
            cur = max(cur, hs1)
        if s1 > cur + 1e-4:
            emit_panel(cur, s1, z0, z1)

        # Perimeter caps (use mk_in on vertical s0/s1 end-caps so raw exterior stone never peeks indoors!)
        mk_end = mk_in if mk_in != mk_out else mk_out
        if axis == "U":
            self.quad(pt(c0, s0, z1), pt(c1, s0, z1), pt(c1, s1, z1), pt(c0, s1, z1), mk_out)
            self.quad(pt(c0, s1, z0), pt(c1, s1, z0), pt(c1, s0, z0), pt(c0, s0, z0), mk_out)
            self.quad(pt(c0, s0, z0), pt(c1, s0, z0), pt(c1, s0, z1), pt(c0, s0, z1), mk_end)
            self.quad(pt(c1, s1, z0), pt(c0, s1, z0), pt(c0, s1, z1), pt(c1, s1, z1), mk_end)
        else:
            self.quad(pt(c0, s0, z1), pt(c0, s1, z1), pt(c1, s1, z1), pt(c1, s0, z1), mk_out)
            self.quad(pt(c1, s0, z0), pt(c1, s1, z0), pt(c0, s1, z0), pt(c0, s0, z0), mk_out)
            self.quad(pt(c1, s0, z0), pt(c0, s0, z0), pt(c0, s0, z1), pt(c1, s0, z1), mk_end)
            self.quad(pt(c0, s1, z0), pt(c1, s1, z0), pt(c1, s1, z1), pt(c0, s1, z1), mk_end)

    def to_object(self, col, root=None, recalc=False):
        if recalc:
            bmesh.ops.remove_doubles(self.bm, verts=self.bm.verts, dist=1e-5)
            bmesh.ops.recalc_face_normals(self.bm, faces=self.bm.faces)
        me = bpy.data.meshes.new(self.name)
        self.bm.to_mesh(me)
        self.bm.free()
        for m in self.mat_list:
            me.materials.append(m)
        obj = bpy.data.objects.new(self.name, me)
        col.objects.link(obj)
        if root:
            obj.parent = root
        return obj

def add_area_light(name, col, root, u, v, z, sx, sy, energy, color=(1.0, 0.90, 0.76), rot_x=0.0, rot_y=0.0):
    ld = bpy.data.lights.new(name, type="AREA")
    ld.shape = "RECTANGLE"
    ld.size = sx; ld.size_y = sy
    ld.energy = energy; ld.color = color
    ob = bpy.data.objects.new(name, ld)
    ob.location = uvz_to_world(u, v, z)
    ob.rotation_euler = (rot_x, rot_y, math.radians(THETA_DEG))
    ob.visible_camera = False
    ob.visible_glossy = False
    ob.visible_transmission = False
    col.objects.link(ob)
    ob.parent = root
    return ob
