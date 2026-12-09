"""Core geometry, FID 761 coordinate frame, procedural PBR shaders & mesh builder for Rank 211:
Circle Pines Cooperative (massing_house_301841609_c6c9ac4, 1000 David Ross Rd, Purdue GIS FID 761)."""
import json
import math
import os
import random
import bpy
import bmesh
from mathutils import Matrix, Vector

BID = "massing_house_301841609_c6c9ac4"
BASE_DIR = "/mnt/c/Users/Tobin/Documents/Blender/PurdueMap"
if not os.path.exists(BASE_DIR):
    BASE_DIR = "C:/Users/Tobin/Documents/Blender/PurdueMap"
SRC_DIR = os.path.join(BASE_DIR, "audit", BID, "second_pass", "sources")
TEX_DIR = os.path.join(BASE_DIR, "audit", BID, "second_pass", "textures")

with open(os.path.join(SRC_DIR, "cp_fid761_frame.json"), "r", encoding="utf-8") as _f:
    FRAME = json.load(_f)

CX = float(FRAME["cx"])
CY = float(FRAME["cy"])
F_TH = math.radians(float(FRAME["theta_deg"]))
F_UX, F_UY = math.cos(F_TH), math.sin(F_TH)
F_VX, F_VY = -math.sin(F_TH), math.cos(F_TH)
RING_XY = [(float(x), float(y)) for x, y in FRAME["ring_xy"]]
RING_UV = [(float(u), float(v)) for u, v in FRAME["ring_uv"]]

# Authoritative 2-story heights (2018 3DEP LiDAR 6.3-6.7m roof + stepped brick parapet crowns & bulkhead!)
H_L1 = 3.25
SLAB_T = 0.24
Z_L2 = 3.25
H_L2 = 3.15
Z_ROOF = 6.55
Z_PARAPET = 6.95
Z_CROWN = 7.35
Z_PENT = 7.95
EXT_WALL_T = 0.34


def f_xy(u, v):
    return CX + u * F_UX + v * F_VX, CY + u * F_UY + v * F_VY


def f_xyz(u, v, z):
    x, y = f_xy(u, v)
    return (x, y, z)


def xy_to_f(x, y):
    dx, dy = x - CX, y - CY
    return dx * F_UX + dy * F_UY, dx * F_VX + dy * F_VY


def ensure_ccw(pts):
    a = sum(pts[i][0] * pts[(i + 1) % len(pts)][1] - pts[(i + 1) % len(pts)][0] * pts[i][1] for i in range(len(pts)))
    return list(pts) if a >= 0 else list(reversed(pts))


def _set_bsdf(mat, color, rough=0.65, metal=0.0, spec=0.45, emit=None, emit_s=0.0):
    nt = mat.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metal
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = spec
    if emit is not None:
        bsdf.inputs["Emission Color"].default_value = (*emit, 1.0)
        bsdf.inputs["Emission Strength"].default_value = emit_s
    return bsdf


def _rot_wall_coord(nt):
    """Exact metric projection along Circle Pines rotated axes (U & V -> 1.000 true scale on ALL walls!)."""
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], sep.inputs["Vector"])
    # Sum of rotated U and V projections: (F_UX + F_VX)*X + (F_UY + F_VY)*Y
    kx = F_UX + F_VX
    ky = F_UY + F_VY
    mx = nt.nodes.new("ShaderNodeMath"); mx.operation = "MULTIPLY"; mx.inputs[1].default_value = kx
    my = nt.nodes.new("ShaderNodeMath"); my.operation = "MULTIPLY"; my.inputs[1].default_value = ky
    add = nt.nodes.new("ShaderNodeMath"); add.operation = "ADD"
    nt.links.new(sep.outputs["X"], mx.inputs[0])
    nt.links.new(sep.outputs["Y"], my.inputs[0])
    nt.links.new(mx.outputs["Value"], add.inputs[0])
    nt.links.new(my.outputs["Value"], add.inputs[1])
    comb = nt.nodes.new("ShaderNodeCombineXYZ")
    nt.links.new(add.outputs["Value"], comb.inputs["X"])
    nt.links.new(sep.outputs["Z"], comb.inputs["Y"])
    return comb.outputs["Vector"]


def _rot_floor_coord(nt, scale_u=1.0, scale_v=1.0):
    """Exact metric projection onto Circle Pines rotated floor axes (U, V)."""
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], sep.inputs["Vector"])

    def _dot(a, b, sc):
        m1 = nt.nodes.new("ShaderNodeMath"); m1.operation = "MULTIPLY"; m1.inputs[1].default_value = a * sc
        m2 = nt.nodes.new("ShaderNodeMath"); m2.operation = "MULTIPLY"; m2.inputs[1].default_value = b * sc
        ad = nt.nodes.new("ShaderNodeMath"); ad.operation = "ADD"
        nt.links.new(sep.outputs["X"], m1.inputs[0]); nt.links.new(sep.outputs["Y"], m2.inputs[0])
        nt.links.new(m1.outputs["Value"], ad.inputs[0]); nt.links.new(m2.outputs["Value"], ad.inputs[1])
        return ad.outputs["Value"]

    comb = nt.nodes.new("ShaderNodeCombineXYZ")
    nt.links.new(_dot(F_UX, F_UY, scale_u), comb.inputs["X"])
    nt.links.new(_dot(F_VX, F_VY, scale_v), comb.inputs["Y"])
    return comb.outputs["Vector"]


def _make_brick_mat(name, col1, col2, mortar, scale=4.2, bw=0.52, bh=0.17, rough=0.76, bump_d=0.012):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    vec = _rot_wall_coord(nt)
    br = nt.nodes.new("ShaderNodeTexBrick")
    br.offset = 0.5
    br.inputs["Color1"].default_value = (*col1, 1.0)
    br.inputs["Color2"].default_value = (*col2, 1.0)
    br.inputs["Mortar"].default_value = (*mortar, 1.0)
    br.inputs["Scale"].default_value = scale
    br.inputs["Mortar Size"].default_value = 0.022
    br.inputs["Mortar Smooth"].default_value = 0.12
    br.inputs["Brick Width"].default_value = bw
    br.inputs["Row Height"].default_value = bh
    nt.links.new(vec, br.inputs["Vector"])
    nt.links.new(br.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = rough
    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = 0.35
    bmp.inputs["Distance"].default_value = bump_d
    nt.links.new(br.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    return m


def _make_floor_tile_mat(name, col1, col2, mortar, scale=2.2, bw=0.95, bh=0.95, rough=0.35):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    vec = _rot_floor_coord(nt, 1.0, 1.0)
    br = nt.nodes.new("ShaderNodeTexBrick")
    br.offset = 0.0
    br.inputs["Color1"].default_value = (*col1, 1.0)
    br.inputs["Color2"].default_value = (*col2, 1.0)
    br.inputs["Mortar"].default_value = (*mortar, 1.0)
    br.inputs["Scale"].default_value = scale
    br.inputs["Mortar Size"].default_value = 0.018
    br.inputs["Brick Width"].default_value = bw
    br.inputs["Row Height"].default_value = bh
    nt.links.new(vec, br.inputs["Vector"])
    nt.links.new(br.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = rough
    return m


def _make_wood_floor_mat(name, c1, c2, mortar, rough=0.34):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    vec = _rot_floor_coord(nt, 1.0, 1.0)
    br = nt.nodes.new("ShaderNodeTexBrick")
    br.offset = 0.38
    br.inputs["Color1"].default_value = (*c1, 1.0)
    br.inputs["Color2"].default_value = (*c2, 1.0)
    br.inputs["Mortar"].default_value = (*mortar, 1.0)
    br.inputs["Scale"].default_value = 1.65
    br.inputs["Mortar Size"].default_value = 0.010
    br.inputs["Brick Width"].default_value = 2.40
    br.inputs["Row Height"].default_value = 0.24
    nt.links.new(vec, br.inputs["Vector"])
    nt.links.new(br.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = rough
    return m


def _make_glass_mat(name, frosted=False):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    geom = nt.nodes.new("ShaderNodeNewGeometry")
    mix = nt.nodes.new("ShaderNodeMixShader")
    transp = nt.nodes.new("ShaderNodeBsdfTransparent")
    transp.inputs["Color"].default_value = (0.94, 0.96, 0.98, 1.0)
    if frosted:
        # True DOUBLE-SIDED milky acid-etched frosted privacy glass (opaque-translucent from BOTH outside & inside!)
        bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
        bsdf.inputs["Base Color"].default_value = (0.88, 0.91, 0.93, 1.0)
        bsdf.inputs["Roughness"].default_value = 0.48
        bsdf.inputs["Specular IOR Level"].default_value = 0.35
        transl = nt.nodes.new("ShaderNodeBsdfTranslucent")
        transl.inputs["Color"].default_value = (0.90, 0.93, 0.95, 1.0)
        mix.inputs["Fac"].default_value = 0.42
        nt.links.new(bsdf.outputs["BSDF"], mix.inputs[1])
        nt.links.new(transl.outputs["BSDF"], mix.inputs[2])
    else:
        gloss = nt.nodes.new("ShaderNodeBsdfGlossy")
        gloss.inputs["Color"].default_value = (0.76, 0.85, 0.92, 1.0)
        gloss.inputs["Roughness"].default_value = 0.06
        fres = nt.nodes.new("ShaderNodeFresnel")
        fres.inputs["IOR"].default_value = 1.48
        mix_f = nt.nodes.new("ShaderNodeMixShader")
        nt.links.new(fres.outputs["Fac"], mix_f.inputs["Fac"])
        nt.links.new(transp.outputs["BSDF"], mix_f.inputs[1])
        nt.links.new(gloss.outputs["BSDF"], mix_f.inputs[2])
        nt.links.new(geom.outputs["Backfacing"], mix.inputs["Fac"])
        nt.links.new(mix_f.outputs["Shader"], mix.inputs[1])
        nt.links.new(transp.outputs["BSDF"], mix.inputs[2])
    nt.links.new(mix.outputs["Shader"], out.inputs["Surface"])
    return m


def _make_img_mat(name, filename, rough=0.45, emit_s=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    tex = nt.nodes.new("ShaderNodeTexImage")
    path = os.path.join(TEX_DIR, filename)
    img = bpy.data.images.load(path, check_existing=True)
    img.pack()
    tex.image = img
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = rough
    if emit_s > 0.0:
        nt.links.new(tex.outputs["Color"], bsdf.inputs["Emission Color"])
        bsdf.inputs["Emission Strength"].default_value = emit_s
    return m


def build_materials():
    M = {}
    # Authentic Mid-Century Modern Dark Red-Brown Multi-Tone Tapestry Brick (1:1 gsv_01..03!)
    M["brick"] = _make_brick_mat("CP_Brick_Tapestry", (0.112, 0.036, 0.026), (0.066, 0.020, 0.015),
                                 (0.145, 0.130, 0.118), scale=3.6, bw=0.52, bh=0.16, rough=0.78)
    M["brick_hearth"] = _make_brick_mat("CP_Brick_Hearth", (0.20, 0.068, 0.048), (0.12, 0.040, 0.030),
                                        (0.24, 0.22, 0.20), scale=4.2, bw=0.50, bh=0.16, rough=0.72)
    M["tile_bath"] = _make_brick_mat("CP_Subway_Tile", (0.91, 0.92, 0.91), (0.87, 0.89, 0.88),
                                     (0.58, 0.60, 0.62), scale=4.0, bw=0.50, bh=0.25, rough=0.20, bump_d=0.004)
    M["tile_floor"] = _make_floor_tile_mat("CP_Bath_Floor_Tile", (0.86, 0.87, 0.86), (0.80, 0.82, 0.81),
                                           (0.54, 0.56, 0.58), scale=2.8, rough=0.28)
    M["slate_foyer"] = _make_floor_tile_mat("CP_Foyer_Slate", (0.16, 0.17, 0.18), (0.11, 0.12, 0.13),
                                            (0.26, 0.25, 0.24), scale=2.0, rough=0.38)
    M["ceiling_act"] = _make_floor_tile_mat("CP_Ceiling_ACT", (0.84, 0.84, 0.82), (0.81, 0.81, 0.79),
                                            (0.60, 0.60, 0.59), scale=1.6, bw=0.98, bh=0.98, rough=0.82)
    M["wood_floor"] = _make_wood_floor_mat("CP_Oak_Floor", (0.31, 0.19, 0.095), (0.24, 0.14, 0.068), (0.12, 0.07, 0.035))

    flat_defs = {
        "coping_bronze": ((0.14, 0.11, 0.095), 0.45, 0.35),
        "eyebrow_white": ((0.88, 0.88, 0.86), 0.38, 0.08),
        "mullion_silver": ((0.64, 0.66, 0.68), 0.30, 0.72),
        "tpo_roof": ((0.76, 0.77, 0.76), 0.78, 0.0),
        "pent_stucco": ((0.52, 0.49, 0.44), 0.82, 0.0),
        "cp_blue": ((0.038, 0.115, 0.42), 0.34, 0.22),
        "limestone": ((0.68, 0.65, 0.59), 0.74, 0.0),
        "concrete": ((0.48, 0.48, 0.46), 0.86, 0.0),
        "asphalt": ((0.085, 0.088, 0.092), 0.88, 0.0),
        "stripe_white": ((0.86, 0.86, 0.84), 0.65, 0.0),
        "grass": ((0.11, 0.21, 0.068), 0.90, 0.0),
        "ornamental_grass": ((0.38, 0.30, 0.16), 0.86, 0.0),
        "bark": ((0.14, 0.095, 0.058), 0.90, 0.0),
        "foliage_leaf": ((0.09, 0.21, 0.065), 0.78, 0.0),
        "pine_dark": ((0.032, 0.088, 0.038), 0.84, 0.0),
        "pine_mid": ((0.050, 0.125, 0.052), 0.82, 0.0),
        "cannon_iron": ((0.055, 0.058, 0.062), 0.40, 0.80),
        "wall_cream": ((0.82, 0.79, 0.73), 0.76, 0.0),
        "wall_pine": ((0.34, 0.19, 0.085), 0.46, 0.0),
        "white_trim": ((0.90, 0.90, 0.88), 0.42, 0.0),
        "oak": ((0.27, 0.155, 0.072), 0.42, 0.0),
        "walnut": ((0.12, 0.065, 0.036), 0.36, 0.0),
        "leather_brown": ((0.11, 0.052, 0.028), 0.38, 0.0),
        "leather_tan": ((0.30, 0.17, 0.08), 0.42, 0.0),
        "fabric_blue": ((0.065, 0.16, 0.38), 0.82, 0.0),
        "fabric_pine": ((0.065, 0.22, 0.115), 0.82, 0.0),
        "fabric_gold": ((0.56, 0.42, 0.14), 0.80, 0.0),
        "fabric_cream": ((0.84, 0.81, 0.75), 0.84, 0.0),
        "felt_green": ((0.042, 0.24, 0.095), 0.92, 0.0),
        "carpet_corr": ((0.20, 0.22, 0.25), 0.90, 0.0),
        "carpet_room": ((0.52, 0.49, 0.44), 0.90, 0.0),
        "steel": ((0.54, 0.56, 0.59), 0.28, 0.88),
        "brass": ((0.72, 0.56, 0.22), 0.24, 0.88),
        "black_metal": ((0.07, 0.07, 0.075), 0.38, 0.72),
        "charcoal": ((0.14, 0.145, 0.15), 0.55, 0.25),
        "red_knob": ((0.58, 0.065, 0.055), 0.30, 0.15),
        "porcelain": ((0.94, 0.94, 0.93), 0.14, 0.0),
        "quartz": ((0.86, 0.85, 0.83), 0.22, 0.0),
        "mirror": ((0.92, 0.93, 0.94), 0.03, 0.98),
        "partition_taupe": ((0.23, 0.19, 0.16), 0.50, 0.0),
        "shower_curtain": ((0.86, 0.88, 0.90), 0.72, 0.0),
        "ember_glow": ((0.95, 0.36, 0.06), 0.4, 0.0),
        "lamp_glow": ((1.0, 0.94, 0.82), 0.2, 0.0),
    }
    for k, (col, rgh, met) in flat_defs.items():
        m = bpy.data.materials.new(f"CP_{k}")
        m.use_nodes = True
        if k == "lamp_glow":
            _set_bsdf(m, col, rgh, met, emit=(1.0, 0.93, 0.80), emit_s=3.4)
        elif k == "ember_glow":
            _set_bsdf(m, col, rgh, met, emit=(1.0, 0.32, 0.04), emit_s=4.2)
        else:
            _set_bsdf(m, col, rgh, met)
        M[k] = m

    M["glass_ext"] = _make_glass_mat("CP_Glass_Ext", frosted=False)
    M["glass_frosted"] = _make_glass_mat("CP_Glass_Frosted", frosted=True)
    M["glass_int"] = _make_glass_mat("CP_Glass_Int", frosted=False)

    imgs = [
        ("tex_monument", "cp_monument_sign.png", 0.72, 0.0),
        ("tex_flag", "cp_american_flag.png", 0.78, 0.0),
        ("tex_heritage", "cp_heritage_plaque.png", 0.35, 0.0),
        ("tex_composite", "cp_composite_board.png", 0.40, 0.0),
        ("tex_banner", "cp_dining_banner.png", 0.75, 0.0),
        ("tex_chore", "cp_chore_board.png", 0.32, 0.0),
        ("tex_study_wb", "cp_study_whiteboard.png", 0.30, 0.0),
        ("tex_laptop", "cp_laptop_ui.png", 0.25, 0.45),
        ("tex_tv", "cp_tv_screen.png", 0.20, 0.65),
        ("tex_purdue_art", "cp_purdue_art.png", 0.42, 0.0),
        ("tex_pennant", "cp_pennant_art.png", 0.45, 0.0),
        ("tex_rug", "cp_lounge_rug.png", 0.88, 0.0),
        ("tex_exit", "cp_exit_sign.png", 0.30, 1.8),
        ("tex_plaque", "cp_room_plaque.png", 0.32, 0.0),
        ("tex_meetings", "cp_meetings_board.png", 0.32, 0.0),
        ("tex_sheet_music", "cp_sheet_music.png", 0.55, 0.0),
    ]
    for k, fn, rgh, em in imgs:
        M[k] = _make_img_mat(f"CP_{k}", fn, rough=rgh, emit_s=em)
    return M


class MeshGroup:
    def __init__(self, name, M, coll):
        self.name = name
        self.M = M
        self.coll = coll
        self.bm = bmesh.new()
        self.uv_layer = self.bm.loops.layers.uv.new("UVMap")
        self.mat_map = {}
        self.mats = []

    def _mi(self, key):
        if key not in self.mat_map:
            self.mat_map[key] = len(self.mats)
            self.mats.append(self.M[key])
        return self.mat_map[key]

    def box(self, x, y, z, sx, sy, sz, mat_key, rx=0.0, ry=0.0, rz=0.0):
        mi = self._mi(mat_key)
        mat = Matrix.Translation((x, y, z)) @ Matrix.Rotation(rz, 4, "Z") @ Matrix.Rotation(ry, 4, "Y") @ Matrix.Rotation(rx, 4, "X")
        ret = bmesh.ops.create_cube(self.bm, size=1.0)
        verts = ret["verts"]
        for v in verts:
            v.co = mat @ Vector((v.co.x * sx, v.co.y * sy, v.co.z * sz))
        vset = set(verts)
        for f in self.bm.faces:
            if all(v in vset for v in f.verts):
                f.material_index = mi

    def fbox(self, u, v, z, su, sv, sz, mat_key, drz=0.0):
        x, y = f_xy(u, v)
        self.box(x, y, z, su, sv, sz, mat_key, rz=F_TH + drz)

    def fbox_mm(self, u0, v0, z0, u1, v1, z1, mat_key):
        self.fbox(0.5 * (u0 + u1), 0.5 * (v0 + v1), 0.5 * (z0 + z1), abs(u1 - u0), abs(v1 - v0), abs(z1 - z0), mat_key)

    def cyl(self, x, y, z0, z1, r, mat_key, segs=12, rx=0.0, ry=0.0, rz=0.0, r_top=None):
        mi = self._mi(mat_key)
        h = max(0.002, abs(z1 - z0))
        rt = r if r_top is None else r_top
        ret = bmesh.ops.create_cone(self.bm, cap_ends=True, cap_tris=False, segments=segs, radius1=r, radius2=rt, depth=h)
        mat = Matrix.Translation((x, y, 0.5 * (z0 + z1))) @ Matrix.Rotation(rz, 4, "Z") @ Matrix.Rotation(ry, 4, "Y") @ Matrix.Rotation(rx, 4, "X")
        verts = ret["verts"]
        for v in verts:
            v.co = mat @ v.co
        vset = set(verts)
        for f in self.bm.faces:
            if all(v in vset for v in f.verts):
                f.material_index = mi

    def sphere(self, x, y, z, rx, ry, rz, mat_key, segs=12, rings=8):
        mi = self._mi(mat_key)
        ret = bmesh.ops.create_uvsphere(self.bm, u_segments=segs, v_segments=rings, radius=1.0)
        verts = ret["verts"]
        for v in verts:
            v.co = Vector((x + v.co.x * rx, y + v.co.y * ry, z + v.co.z * rz))
        vset = set(verts)
        for f in self.bm.faces:
            if all(v in vset for v in f.verts):
                f.material_index = mi

    def prism(self, poly_xy, z0, z1, mat_key):
        pts = ensure_ccw(poly_xy)
        mi = self._mi(mat_key)
        bot = [self.bm.verts.new((x, y, z0)) for x, y in pts]
        top = [self.bm.verts.new((x, y, z1)) for x, y in pts]
        fb = self.bm.faces.new(list(reversed(bot))); fb.material_index = mi
        ft = self.bm.faces.new(top); ft.material_index = mi
        n = len(pts)
        for i in range(n):
            j = (i + 1) % n
            fs = self.bm.faces.new((bot[i], bot[j], top[j], top[i])); fs.material_index = mi

    def quad_uv(self, p0, p1, p2, p3, mat_key, uvs=((0, 0), (1, 0), (1, 1), (0, 1))):
        mi = self._mi(mat_key)
        vs = [self.bm.verts.new(p) for p in (p0, p1, p2, p3)]
        f = self.bm.faces.new(vs)
        f.material_index = mi
        for loop, uv in zip(f.loops, uvs):
            loop[self.uv_layer].uv = uv

    def curved_arc_shell(self, cx, cy, z0, z1, r_in, r_out, a0, a1, mat_key, segs=16):
        mi = self._mi(mat_key)
        da = (a1 - a0) / segs
        for i in range(segs):
            t0, t1 = a0 + i * da, a0 + (i + 1) * da
            c0, s0, c1, s1 = math.cos(t0), math.sin(t0), math.cos(t1), math.sin(t1)
            pts = [
                (cx + r_in * c0, cy + r_in * s0, z0), (cx + r_out * c0, cy + r_out * s0, z0),
                (cx + r_out * c1, cy + r_out * s1, z0), (cx + r_in * c1, cy + r_in * s1, z0),
                (cx + r_in * c0, cy + r_in * s0, z1), (cx + r_out * c0, cy + r_out * s0, z1),
                (cx + r_out * c1, cy + r_out * s1, z1), (cx + r_in * c1, cy + r_in * s1, z1),
            ]
            vs = [self.bm.verts.new(p) for p in pts]
            for idx in ((0, 3, 2, 1), (4, 5, 6, 7), (1, 2, 6, 5), (3, 0, 4, 7)):
                self.bm.faces.new((vs[idx[0]], vs[idx[1]], vs[idx[2]], vs[idx[3]])).material_index = mi

    def wall_seg_with_openings(self, p0, p1, z0, z1, thick, ops, mat_key, inner_mat_key=None):
        dx, dy = p1[0] - p0[0], p1[1] - p0[1]
        L = math.hypot(dx, dy)
        if L < 1e-4:
            return
        ux, uy = dx / L, dy / L
        inx, iny = -uy, ux
        rz = math.atan2(uy, ux)
        t_cuts = sorted(set([0.0, L] + [max(0.0, min(L, t)) for (a, b, _, _) in ops for t in (a, b)]))
        z_cuts = sorted(set([z0, z1] + [max(z0, min(z1, z)) for (_, _, za, zb) in ops for z in (za, zb)]))
        for i in range(len(t_cuts) - 1):
            ta, tb = t_cuts[i], t_cuts[i + 1]
            if tb - ta < 0.01:
                continue
            tm = 0.5 * (ta + tb)
            for j in range(len(z_cuts) - 1):
                za, zb = z_cuts[j], z_cuts[j + 1]
                if zb - za < 0.01:
                    continue
                zm = 0.5 * (za + zb)
                if any(a < tm < b and zaa < zm < zbb for (a, b, zaa, zbb) in ops):
                    continue
                px = p0[0] + ux * tm
                py = p0[1] + uy * tm
                if inner_mat_key and inner_mat_key != mat_key:
                    t_out = thick * 0.65
                    t_in = thick - t_out
                    self.box(px + inx * (t_out * 0.5), py + iny * (t_out * 0.5), zm, tb - ta, t_out, zb - za, mat_key, rz=rz)
                    self.box(px + inx * (t_out + t_in * 0.5), py + iny * (t_out + t_in * 0.5), zm, tb - ta, t_in, zb - za, inner_mat_key, rz=rz)
                else:
                    self.box(px + inx * (thick * 0.5), py + iny * (thick * 0.5), zm, tb - ta, thick, zb - za, mat_key, rz=rz)

    def add_tree(self, x, y, z0, height=9.2, crown_r=3.4, seed=1):
        """Lush multi-branch deciduous campus tree w/ trunk-attached primary+secondary limbs & dense organic multi-cluster canopy!"""
        rng = random.Random(seed)
        th = height * 0.42
        self.cyl(x, y, z0, z0 + th, 0.23, "bark", segs=8, r_top=0.14)
        p_fork = Vector((x, y, z0 + th * 0.88))

        def _limb(pa, pb, r0, r1):
            dv = pb - pa
            blen = dv.length
            if blen < 0.05:
                return
            q = Vector((0, 0, 1)).rotation_difference(dv.normalized())
            mat = Matrix.Translation(0.5 * (pa + pb)) @ q.to_matrix().to_4x4()
            mi_b = self._mi("bark")
            ret = bmesh.ops.create_cone(self.bm, cap_ends=True, cap_tris=False, segments=6, radius1=r0, radius2=r1, depth=blen)
            vs = ret["verts"]
            for v in vs:
                v.co = mat @ v.co
            vset = set(vs)
            for f in self.bm.faces:
                if all(v in vset for v in f.verts):
                    f.material_index = mi_b

        clusters = []
        for b in range(6):
            ang = b * (2 * math.pi / 6.0) + rng.uniform(-0.22, 0.22)
            bl = crown_r * rng.uniform(0.42, 0.68)
            bz1 = z0 + th + height * rng.uniform(0.20, 0.38)
            p_tip = Vector((x + math.cos(ang) * bl, y + math.sin(ang) * bl, bz1))
            _limb(p_fork, p_tip, 0.095, 0.045)
            clusters.append((p_tip.x, p_tip.y, p_tip.z, crown_r * rng.uniform(0.36, 0.46)))
            # Secondary fork limbs anchoring dense mid & upper crown clusters!
            for sub in (-0.42, 0.42):
                a2 = ang + sub
                sl = crown_r * rng.uniform(0.26, 0.40)
                p_sub = p_tip + Vector((math.cos(a2) * sl, math.sin(a2) * sl, height * rng.uniform(0.08, 0.18)))
                _limb(p_tip, p_sub, 0.045, 0.022)
                clusters.append((p_sub.x, p_sub.y, p_sub.z, crown_r * rng.uniform(0.28, 0.38)))
        clusters.append((x, y, z0 + height * 0.82, crown_r * 0.46))
        clusters.append((x, y, z0 + height * 0.66, crown_r * 0.42))

        # Pure feathery multi-tone organic leaf-frond clusters hugging every limb tightly (ZERO spheres, ZERO confetti!)
        for ci, (tx, ty, tz, cr) in enumerate(clusters):
            mi1 = self._mi("foliage_leaf")
            mi2 = self._mi("pine_mid")
            for k in range(44):
                rad = cr * rng.uniform(0.06, 0.78)
                a1 = rng.uniform(0, 2 * math.pi)
                a2 = rng.uniform(-0.60, 0.78)
                lx = tx + rad * math.cos(a1) * math.cos(a2)
                ly = ty + rad * math.sin(a1) * math.cos(a2)
                lz = tz + rad * math.sin(a2) * 0.75
                sz = rng.uniform(0.24, 0.42)
                ryaw = rng.uniform(0, 2 * math.pi)
                ca, sa = math.cos(ryaw), math.sin(ryaw)
                tilt = rng.uniform(-0.26, 0.28)
                vs = [self.bm.verts.new(p) for p in (
                    (lx - ca * sz, ly - sa * sz, lz - tilt * sz),
                    (lx + sa * sz * 0.65, ly - ca * sz * 0.65, lz + sz * 0.28),
                    (lx + ca * sz, ly + sa * sz, lz + tilt * sz),
                    (lx - sa * sz * 0.65, ly + ca * sz * 0.65, lz - sz * 0.22),
                )]
                self.bm.faces.new(vs).material_index = mi1 if (k + ci) % 3 != 0 else mi2

    def add_pine_tree(self, x, y, z0, height=6.4, base_r=1.65, seed=1):
        """Signature Circle Pines lush dense pyramidal evergreen spruce/pine tree (inner cone core + 18 layered tiers!)."""
        rng = random.Random(seed)
        self.cyl(x, y, z0, z0 + height * 0.30, 0.16, "bark", segs=8, r_top=0.12)
        # Solid inner dark evergreen foliage core eliminates see-through layer gaps (1:1 lush spruce in gsv_03!)
        self.cyl(x, y, z0 + 0.45, z0 + height * 0.96, base_r * 0.62, "pine_dark", segs=12, r_top=0.06)
        tiers = 18
        for t in range(tiers):
            frac = t / float(tiers - 1)
            tz = z0 + 0.50 + frac * (height - 0.65)
            tr = base_r * (1.0 - frac * 0.84)
            n_fronds = max(7, int(18 - frac * 10))
            mi = self._mi("pine_dark" if t % 2 == 0 else "pine_mid")
            for k in range(n_fronds):
                ang = k * (2 * math.pi / n_fronds) + t * 0.39 + rng.uniform(-0.18, 0.18)
                ca, sa = math.cos(ang), math.sin(ang)
                px, py = -sa, ca
                fl = tr * rng.uniform(0.86, 1.14)
                fw = max(0.16, tr * 0.30)
                p0 = (x + ca * 0.06, y + sa * 0.06, tz + 0.22)
                p1 = (x + ca * (fl * 0.62) + px * fw, y + sa * (fl * 0.62) + py * fw, tz - 0.04)
                p2 = (x + ca * fl, y + sa * fl, tz - 0.28)
                p3 = (x + ca * (fl * 0.62) - px * fw, y + sa * (fl * 0.62) - py * fw, tz - 0.04)
                self.bm.faces.new([self.bm.verts.new(p) for p in (p0, p1, p2, p3)]).material_index = mi

    def add_grass_tuft(self, x, y, z0, r=0.45, h=1.15, seed=1):
        """Slender arching ornamental golden fountain-grass reeds (organic alternative to boxy leaf cards!)."""
        rng = random.Random(seed)
        for _ in range(28):
            ang = rng.uniform(0, 2 * math.pi)
            dr = rng.uniform(0.03, r * 0.55)
            bh = h * rng.uniform(0.68, 1.05)
            tilt = rng.uniform(0.12, 0.38)
            bx = x + math.cos(ang) * (dr + math.sin(tilt) * bh * 0.45)
            by = y + math.sin(ang) * (dr + math.sin(tilt) * bh * 0.45)
            self.cyl(bx, by, z0, z0 + bh, 0.024, "ornamental_grass", segs=5,
                     rx=-math.sin(ang) * tilt, ry=math.cos(ang) * tilt, r_top=0.004)

    def add_shrub(self, x, y, z0, rx=0.8, ry=0.8, rz=0.75, mat_key="pine_mid", seed=1):
        rng = random.Random(seed)
        mi = self._mi(mat_key)
        for _ in range(44):
            a = rng.uniform(0, 2 * math.pi)
            r = rng.uniform(0.15, 1.0)
            lx = x + rx * r * math.cos(a)
            ly = y + ry * r * math.sin(a)
            lz = z0 + rz * rng.uniform(0.12, 0.96)
            sz = rng.uniform(0.16, 0.28)
            ca, sa = math.cos(a), math.sin(a)
            vs = [self.bm.verts.new(p) for p in (
                (lx - ca * sz, ly - sa * sz, lz),
                (lx + sa * sz * 0.6, ly - ca * sz * 0.6, lz + sz * 0.45),
                (lx + ca * sz, ly + sa * sz, lz + sz * 0.15),
                (lx - sa * sz * 0.6, ly + ca * sz * 0.6, lz - sz * 0.15),
            )]
            self.bm.faces.new(vs).material_index = mi

    def finalize(self):
        me = bpy.data.meshes.new(self.name)
        bmesh.ops.recalc_face_normals(self.bm, faces=self.bm.faces)
        self.bm.to_mesh(me)
        self.bm.free()
        for m in self.mats:
            me.materials.append(m)
        obj = bpy.data.objects.new(self.name, me)
        self.coll.objects.link(obj)
        return obj
