"""Knoy Hall of Technology: second-pass builder (bpy).

Starts from the first-pass asset (base SHA checked), removes the first-pass
exterior shell and roof objects, rebuilds the exterior from the registered
GIS ring with LiDAR storey heights (geometry in build_knoy_hall_geometry*.py),
keeps and re-levels the first-pass interior, adds the second-pass interior,
then packs and saves compressed.

  python audit/second_pass_rossen_next30/tools/run_blender.py --building knoy_hall -- \
      --python <this file> -- --base <r00 copy .blend> --out <absolute asset path>

Per-revision copies build_knoy_hall_second_pass_rNN.py import the matching
build_knoy_hall_geometry_rNN.py.
"""
import bpy
import bmesh
import hashlib
import importlib.util
import math
import os
import re
import sys
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
_m = re.search(r"(_r\d+)\.py$", os.path.basename(__file__))
SUFFIX = _m.group(1) if _m else ""
_spec = importlib.util.spec_from_file_location(
    "knoy_geom", os.path.join(HERE, "build_knoy_hall_geometry%s.py" % SUFFIX))
G = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(G)

REV = G.REV
BASE_SHA = "45e8c72b96205df43fc0bd89251e2766fc4c754ce14d6e4b257eccf33cbe1016"
COLL = "Asset_knoy_hall"
ROOT = "AssetRoot_knoy_hall"
OLD_FFL = {2: 4.48, 3: 8.96, 4: 13.44}
LOG = []


def log(*a):
    s = " ".join(str(x) for x in a)
    LOG.append(s)
    print("[knoy]", s)


def args():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    out = {"base": None, "out": None, "inv": None, "log": None, "dry": False}
    i = 0
    while i < len(argv):
        if argv[i] in ("--base", "--out", "--inv", "--log") and i + 1 < len(argv):
            out[argv[i][2:]] = argv[i + 1]
            i += 2
        elif argv[i] == "--dry":
            out["dry"] = True
            i += 1
        else:
            i += 1
    return out


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


# ====================================================================== mesh
class MB:
    """Small mesh builder: deduplicated vertices, per-face material, per-loop UV."""

    def __init__(self, name):
        self.name = name
        self.verts, self.vmap = [], {}
        self.faces, self.fmat, self.fuv = [], [], []
        self.mats = []

    def vid(self, p):
        key = (round(p[0], 4), round(p[1], 4), round(p[2], 4))
        i = self.vmap.get(key)
        if i is None:
            i = len(self.verts)
            self.vmap[key] = i
            self.verts.append(key)
        return i

    def mi(self, mat):
        if mat not in self.mats:
            self.mats.append(mat)
        return self.mats.index(mat)

    def face(self, ps, mat, uvs=None, normal=None):
        ps = [tuple(p) for p in ps]
        if normal is not None:
            n = newell(ps)
            if n[0] * normal[0] + n[1] * normal[1] + n[2] * normal[2] < 0:
                ps = ps[::-1]
                if uvs is not None:
                    uvs = uvs[::-1]
        idx = [self.vid(p) for p in ps]
        clean, cuv = [], []
        for j, i in enumerate(idx):
            if i not in clean:
                clean.append(i)
                cuv.append(uvs[j] if uvs is not None else None)
        if len(clean) < 3:
            return
        if uvs is None:
            cuv = auto_uv([self.verts[i] for i in clean])
        self.faces.append(clean)
        self.fmat.append(self.mi(mat))
        self.fuv.append(cuv)

    def box(self, lo, hi, mat, skip=()):
        x0, y0, z0 = lo
        x1, y1, z1 = hi
        c = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0),
             (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]
        sides = {"-z": ([0, 3, 2, 1], (0, 0, -1)), "+z": ([4, 5, 6, 7], (0, 0, 1)),
                 "-y": ([0, 1, 5, 4], (0, -1, 0)), "+y": ([2, 3, 7, 6], (0, 1, 0)),
                 "-x": ([3, 0, 4, 7], (-1, 0, 0)), "+x": ([1, 2, 6, 5], (1, 0, 0))}
        for key, (ids, n) in sides.items():
            if key not in skip:
                self.face([c[i] for i in ids], mat, normal=n)

    def prism(self, poly, z0, z1, mat_side, mat_top=None, mat_bot=None, top=True, bottom=True):
        """Vertical prism over a 2D polygon (any orientation)."""
        cw = G.signed_area(poly) < 0
        n = len(poly)
        for i in range(n):
            a, b = poly[i], poly[(i + 1) % n]
            d = G.unit(G.sub(b, a))
            no = G.n_out(d) if cw else G.n_in(d)
            L = G.length(G.sub(b, a))
            self.face([(a[0], a[1], z0), (b[0], b[1], z0), (b[0], b[1], z1), (a[0], a[1], z1)],
                      mat_side, uvs=[(0, z0), (L, z0), (L, z1), (0, z1)], normal=(no[0], no[1], 0))
        if top:
            self.face([(p[0], p[1], z1) for p in poly], mat_top or mat_side, normal=(0, 0, 1))
        if bottom:
            self.face([(p[0], p[1], z0) for p in poly], mat_bot or mat_side, normal=(0, 0, -1))

    def oriented_box(self, a, b, half_w, z0, z1, mat):
        """Box along the 2D segment a->b, half width half_w."""
        d = G.unit(G.sub(b, a))
        o = G.mul(G.n_in(d), half_w)
        poly = [G.sub(a, o), G.sub(b, o), G.add(b, o), G.add(a, o)]
        self.prism(poly, z0, z1, mat)

    def cylinder(self, c, r, z0, z1, mat, seg=12, top=True):
        poly = [(c[0] + r * math.cos(2 * math.pi * i / seg), c[1] + r * math.sin(2 * math.pi * i / seg))
                for i in range(seg)]
        self.prism(poly, z0, z1, mat, top=top)

    def build(self, coll, root, name=None):
        me = bpy.data.meshes.new(name or self.name)
        me.from_pydata(self.verts, [], self.faces)
        for m in self.mats:
            me.materials.append(m)
        me.polygons.foreach_set("material_index", self.fmat)
        uvl = me.uv_layers.new(name="UVMap")
        flat = []
        for poly_uv in self.fuv:
            for uv in poly_uv:
                flat.extend(uv)
        uvl.data.foreach_set("uv", flat)
        me.validate(clean_customdata=False)
        me.update()
        ob = bpy.data.objects.new(name or self.name, me)
        coll.objects.link(ob)
        ob.parent = root
        return ob


def newell(ps):
    nx = ny = nz = 0.0
    n = len(ps)
    for i in range(n):
        x1, y1, z1 = ps[i]
        x2, y2, z2 = ps[(i + 1) % n]
        nx += (y1 - y2) * (z1 + z2)
        ny += (z1 - z2) * (x1 + x2)
        nz += (x1 - x2) * (y1 + y2)
    return (nx, ny, nz)


def auto_uv(ps):
    n = newell(ps)
    ax = max(range(3), key=lambda i: abs(n[i]))
    if ax == 2:
        return [(p[0], p[1]) for p in ps]
    if ax == 0:
        return [(p[1], p[2]) for p in ps]
    return [(p[0], p[2]) for p in ps]


def p3(p2, z):
    return (p2[0], p2[1], z)


# ================================================================= materials
MATS = {}


def _new_mat(name):
    m = bpy.data.materials.get(name)
    if m:
        bpy.data.materials.remove(m)
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    out.location = (600, 0)
    return m, nt, out


def principled(name, color, rough=0.8, metal=0.0, emit=None, emit_strength=0.0):
    m, nt, out = _new_mat(name)
    b = nt.nodes.new("ShaderNodeBsdfPrincipled")
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if emit is not None:
        b.inputs["Emission Color"].default_value = (*emit, 1)
        b.inputs["Emission Strength"].default_value = emit_strength
    nt.links.new(b.outputs[0], out.inputs[0])
    m.diffuse_color = (*color, 1)
    return m


def uv_node(nt):
    t = nt.nodes.new("ShaderNodeTexCoord")
    return t.outputs["UV"]


def mat_brick(name="KNOY2_Brick_RedBrown"):
    m, nt, out = _new_mat(name)
    L = nt.links
    b = nt.nodes.new("ShaderNodeBsdfPrincipled")
    b.inputs["Roughness"].default_value = 0.88
    br = nt.nodes.new("ShaderNodeTexBrick")
    br.offset = 0.5
    br.squash = 1.0
    # r02: warmer, more saturated red-brown (r01 rendered at HSV sat ~0.24 vs ~0.40 in the photos)
    br.inputs["Color1"].default_value = (0.32, 0.078, 0.030, 1)
    br.inputs["Color2"].default_value = (0.26, 0.063, 0.025, 1)
    br.inputs["Mortar"].default_value = (0.45, 0.40, 0.36, 1)   # r02: light grey mortar (close-ups)
    br.inputs["Scale"].default_value = 1.0
    br.inputs["Mortar Size"].default_value = 0.0095
    br.inputs["Mortar Smooth"].default_value = 0.1
    br.inputs["Bias"].default_value = 0.0
    br.inputs["Brick Width"].default_value = 0.2032
    br.inputs["Row Height"].default_value = 0.0677
    L.new(uv_node(nt), br.inputs["Vector"])
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 0.35
    noise.inputs["Detail"].default_value = 3.0
    L.new(uv_node(nt), noise.inputs["Vector"])
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.blend_type = "MULTIPLY"
    mix.inputs[0].default_value = 0.25
    L.new(add_flashing(nt, br), mix.inputs[6])     # r02: dark flashed bricks
    L.new(noise.outputs["Color"], mix.inputs[7])
    L.new(mix.outputs[2], b.inputs["Base Color"])
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.15
    bump.invert = True
    L.new(br.outputs["Fac"], bump.inputs["Height"])
    L.new(bump.outputs["Normal"], b.inputs["Normal"])
    L.new(b.outputs[0], out.inputs[0])
    m.diffuse_color = (0.29, 0.070, 0.028, 1)
    return m


def mat_glass(name="KNOY2_Glass_BronzeTint"):
    m, nt, out = _new_mat(name)
    L = nt.links
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    tr.inputs["Color"].default_value = (0.20, 0.19, 0.17, 1)
    gl = nt.nodes.new("ShaderNodeBsdfGlossy")
    gl.inputs["Color"].default_value = (0.85, 0.85, 0.88, 1)
    gl.inputs["Roughness"].default_value = 0.05
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.35
    base = nt.nodes.new("ShaderNodeMath")
    base.operation = "ADD"
    base.use_clamp = True
    base.inputs[1].default_value = 0.10
    L.new(lw.outputs["Fresnel"], base.inputs[0])
    mix = nt.nodes.new("ShaderNodeMixShader")
    L.new(base.outputs[0], mix.inputs[0])
    L.new(tr.outputs[0], mix.inputs[1])
    L.new(gl.outputs[0], mix.inputs[2])
    L.new(mix.outputs[0], out.inputs[0])
    m.diffuse_color = (0.06, 0.07, 0.08, 1)
    return m


FLASH_FRACTION = 0.18                 # r01 review (materials): 15-20 % dark flashed stretchers
FLASH_TINT = (0.50, 0.55, 0.62)       # multiplier: darker, browner brick (estimate)


def add_flashing(nt, br):
    """r02: dark flashed bricks.  A second brick texture with the same layout (so the same
    per-brick hash) gives each brick its tint value; a constant colour ramp turns the lowest
    FLASH_FRACTION of bricks into a darkening multiplier.  The mask's mortar is white, so the
    joints keep their colour.  Returns the socket with the flashed brick colour."""
    L = nt.links
    mk = nt.nodes.new("ShaderNodeTexBrick")
    mk.offset = br.offset
    mk.squash = br.squash
    mk.offset_frequency = br.offset_frequency
    mk.squash_frequency = br.squash_frequency
    for nm in ("Scale", "Mortar Size", "Mortar Smooth", "Bias", "Brick Width", "Row Height"):
        mk.inputs[nm].default_value = br.inputs[nm].default_value
    mk.inputs["Color1"].default_value = (0.0, 0.0, 0.0, 1)
    mk.inputs["Color2"].default_value = (1.0, 1.0, 1.0, 1)
    mk.inputs["Mortar"].default_value = (1.0, 1.0, 1.0, 1)
    L.new(uv_node(nt), mk.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.interpolation = "CONSTANT"
    ramp.color_ramp.elements[0].position = 0.0
    ramp.color_ramp.elements[0].color = (*FLASH_TINT, 1)
    ramp.color_ramp.elements[1].position = FLASH_FRACTION
    ramp.color_ramp.elements[1].color = (1.0, 1.0, 1.0, 1)
    L.new(mk.outputs["Color"], ramp.inputs[0])
    mul = nt.nodes.new("ShaderNodeMix")
    mul.data_type = "RGBA"
    mul.blend_type = "MULTIPLY"
    mul.inputs[0].default_value = 1.0
    L.new(br.outputs["Color"], mul.inputs[6])
    L.new(ramp.outputs[0], mul.inputs[7])
    return mul.outputs[2]


def mat_speckle(name, base, speck, scale, rough=0.35):
    m, nt, out = _new_mat(name)
    L = nt.links
    b = nt.nodes.new("ShaderNodeBsdfPrincipled")
    b.inputs["Roughness"].default_value = rough
    vo = nt.nodes.new("ShaderNodeTexVoronoi")
    vo.inputs["Scale"].default_value = scale
    L.new(uv_node(nt), vo.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.0
    ramp.color_ramp.elements[0].color = (*speck, 1)
    ramp.color_ramp.elements[1].position = 0.12
    ramp.color_ramp.elements[1].color = (*base, 1)
    L.new(vo.outputs["Distance"], ramp.inputs[0])
    L.new(ramp.outputs[0], b.inputs["Base Color"])
    L.new(b.outputs[0], out.inputs[0])
    m.diffuse_color = (*base, 1)
    return m


def mat_louver(name="KNOY2_Band_LightVerticalStripes"):
    """r02: light band with dark vertical joints every 0.11 m (the striped band under the
    ENT/SED L1 glass in p38 / featured / hist152; louvres or blinds, not identified).
    Brick texture with offset 0 and 10 m rows, so only the vertical joints show."""
    m, nt, out = _new_mat(name)
    L = nt.links
    b = nt.nodes.new("ShaderNodeBsdfPrincipled")
    b.inputs["Roughness"].default_value = 0.6
    br = nt.nodes.new("ShaderNodeTexBrick")
    br.offset = 0.0
    br.squash = 1.0
    br.inputs["Color1"].default_value = (0.52, 0.48, 0.43, 1)
    br.inputs["Color2"].default_value = (0.48, 0.44, 0.40, 1)
    br.inputs["Mortar"].default_value = (0.16, 0.08, 0.05, 1)
    br.inputs["Scale"].default_value = 1.0
    br.inputs["Mortar Size"].default_value = 0.03
    br.inputs["Mortar Smooth"].default_value = 0.1
    br.inputs["Bias"].default_value = 0.0
    br.inputs["Brick Width"].default_value = 0.11
    br.inputs["Row Height"].default_value = 10.0
    L.new(uv_node(nt), br.inputs["Vector"])
    L.new(br.outputs["Color"], b.inputs["Base Color"])
    L.new(b.outputs[0], out.inputs[0])
    m.diffuse_color = (0.45, 0.41, 0.37, 1)
    return m


def mat_soldier(name="KNOY2_Brick_SoldierCourse"):
    """r02: soldier course (bricks on end) for the strip-window aprons: same brick colours as
    mat_brick, vertical joints every 0.0677 m and no bed joints inside the band."""
    m, nt, out = _new_mat(name)
    L = nt.links
    b = nt.nodes.new("ShaderNodeBsdfPrincipled")
    b.inputs["Roughness"].default_value = 0.88
    br = nt.nodes.new("ShaderNodeTexBrick")
    br.offset = 0.0
    br.squash = 1.0
    br.inputs["Color1"].default_value = (0.32, 0.078, 0.030, 1)
    br.inputs["Color2"].default_value = (0.26, 0.063, 0.025, 1)
    br.inputs["Mortar"].default_value = (0.45, 0.40, 0.36, 1)
    br.inputs["Scale"].default_value = 1.0
    br.inputs["Mortar Size"].default_value = 0.0095
    br.inputs["Mortar Smooth"].default_value = 0.1
    br.inputs["Bias"].default_value = 0.0
    br.inputs["Brick Width"].default_value = 0.0677
    br.inputs["Row Height"].default_value = 10.0
    L.new(uv_node(nt), br.inputs["Vector"])
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 0.35
    noise.inputs["Detail"].default_value = 3.0
    L.new(uv_node(nt), noise.inputs["Vector"])
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.blend_type = "MULTIPLY"
    mix.inputs[0].default_value = 0.25
    L.new(add_flashing(nt, br), mix.inputs[6])     # r02: dark flashed bricks
    L.new(noise.outputs["Color"], mix.inputs[7])
    L.new(mix.outputs[2], b.inputs["Base Color"])
    L.new(b.outputs[0], out.inputs[0])
    m.diffuse_color = (0.29, 0.070, 0.028, 1)
    return m


def mat_grid_ceiling(name="KNOY2_Ceiling_AcousticGrid"):
    m, nt, out = _new_mat(name)
    L = nt.links
    b = nt.nodes.new("ShaderNodeBsdfPrincipled")
    b.inputs["Roughness"].default_value = 0.95
    br = nt.nodes.new("ShaderNodeTexBrick")
    br.offset = 0.0
    br.inputs["Color1"].default_value = (0.78, 0.77, 0.74, 1)
    br.inputs["Color2"].default_value = (0.75, 0.74, 0.71, 1)
    br.inputs["Mortar"].default_value = (0.55, 0.55, 0.55, 1)
    br.inputs["Scale"].default_value = 1.0
    br.inputs["Mortar Size"].default_value = 0.012
    br.inputs["Brick Width"].default_value = 1.2192
    br.inputs["Row Height"].default_value = 0.6096
    L.new(uv_node(nt), br.inputs["Vector"])
    L.new(br.outputs["Color"], b.inputs["Base Color"])
    L.new(b.outputs[0], out.inputs[0])
    m.diffuse_color = (0.77, 0.76, 0.73, 1)
    return m


def mat_flag_us(name="KNOY2_Flag_US"):
    m, nt, out = _new_mat(name)
    L = nt.links
    b = nt.nodes.new("ShaderNodeBsdfPrincipled")
    b.inputs["Roughness"].default_value = 0.9
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    L.new(uv_node(nt), sep.inputs[0])
    # stripes: 13 bands over v in [0,1]
    mulv = nt.nodes.new("ShaderNodeMath")
    mulv.operation = "MULTIPLY"
    mulv.inputs[1].default_value = 13.0
    L.new(sep.outputs[1], mulv.inputs[0])
    flo = nt.nodes.new("ShaderNodeMath")
    flo.operation = "FLOOR"
    L.new(mulv.outputs[0], flo.inputs[0])
    mod = nt.nodes.new("ShaderNodeMath")
    mod.operation = "MODULO"
    mod.inputs[1].default_value = 2.0
    L.new(flo.outputs[0], mod.inputs[0])
    stripes = nt.nodes.new("ShaderNodeMix")
    stripes.data_type = "RGBA"
    stripes.inputs[6].default_value = (0.45, 0.02, 0.03, 1)
    stripes.inputs[7].default_value = (0.85, 0.85, 0.85, 1)
    L.new(mod.outputs[0], stripes.inputs[0])
    cu = nt.nodes.new("ShaderNodeMath")
    cu.operation = "LESS_THAN"
    cu.inputs[1].default_value = 0.4
    L.new(sep.outputs[0], cu.inputs[0])
    cv = nt.nodes.new("ShaderNodeMath")
    cv.operation = "GREATER_THAN"
    cv.inputs[1].default_value = 0.46
    L.new(sep.outputs[1], cv.inputs[0])
    cand = nt.nodes.new("ShaderNodeMath")
    cand.operation = "MULTIPLY"
    L.new(cu.outputs[0], cand.inputs[0])
    L.new(cv.outputs[0], cand.inputs[1])
    canton = nt.nodes.new("ShaderNodeMix")
    canton.data_type = "RGBA"
    canton.inputs[7].default_value = (0.03, 0.05, 0.2, 1)
    L.new(cand.outputs[0], canton.inputs[0])
    L.new(stripes.outputs[2], canton.inputs[6])
    L.new(canton.outputs[2], b.inputs["Base Color"])
    L.new(b.outputs[0], out.inputs[0])
    m.diffuse_color = (0.5, 0.2, 0.2, 1)
    return m


def make_materials():
    M = MATS
    M["brick"] = mat_brick()
    M["coping"] = principled("KNOY2_Coping_PaleCream", (0.62, 0.56, 0.44), 0.7)
    # r02: near-black bronze anodised frames (close-ups); r01 (0.05, 0.035, 0.025)
    M["bronze"] = principled("KNOY2_Metal_DarkBronze", (0.023, 0.018, 0.016), 0.35, 0.6)
    M["glass"] = mat_glass()
    M["soldier"] = mat_soldier()
    M["cap_dark"] = principled("KNOY2_Coping_DarkMetal", (0.04, 0.03, 0.025), 0.45, 0.6)
    M["door_tan"] = principled("KNOY2_Door_Tan_Painted", (0.45, 0.36, 0.24), 0.6, 0.1)
    M["ada_blue"] = principled("KNOY2_Sign_Accessible_Blue", (0.02, 0.10, 0.45), 0.5)
    M["walk"] = principled("KNOY2_Walk_Concrete", (0.33, 0.31, 0.27), 0.9)
    M["membrane"] = principled("KNOY2_Roof_Membrane_LightGrey", (0.55, 0.55, 0.53), 0.9)
    M["paint"] = principled("KNOY2_Interior_Paint_Warm", (0.70, 0.68, 0.62), 0.85)
    # r02 (r01 review, interior materials): near-uniform light VCT with faint mottling instead of
    # the r01 checkerboard; warm tan terrazzo with dark specks (psd 4198 lobby photo, about sRGB
    # #B5A28B; r01 was a neutral grey-beige)
    M["vct"] = mat_speckle("KNOY2_Floor_VCT", (0.60, 0.58, 0.53), (0.50, 0.48, 0.44), 40.0, 0.45)
    M["terrazzo"] = mat_speckle("KNOY2_Floor_Terrazzo", (0.46, 0.37, 0.27), (0.10, 0.07, 0.05), 60.0, 0.3)
    M["ceiling"] = mat_grid_ceiling()
    M["troffer"] = principled("KNOY2_Light_Troffer", (0.9, 0.9, 0.88), 0.4, 0.0,
                              emit=(1.0, 0.97, 0.9), emit_strength=1.6)
    M["concrete"] = principled("KNOY2_Concrete", (0.46, 0.45, 0.42), 0.9)
    M["pv"] = principled("KNOY2_PV_Module", (0.018, 0.025, 0.05), 0.15, 0.2)
    M["alu"] = principled("KNOY2_Aluminium_Silver", (0.72, 0.72, 0.74), 0.35, 1.0)
    M["thermal"] = principled("KNOY2_SolarThermal_Collector", (0.03, 0.03, 0.035), 0.25, 0.3)
    M["rtu"] = principled("KNOY2_RTU_Metal", (0.62, 0.62, 0.6), 0.5, 0.4)
    M["white_unit"] = principled("KNOY2_Rooftop_Unit_White", (0.8, 0.8, 0.78), 0.5, 0.1)
    M["paver"] = principled("KNOY2_Roof_Pavers", (0.5, 0.48, 0.45), 0.85)
    M["rail"] = principled("KNOY2_Rail_Black", (0.02, 0.02, 0.02), 0.45, 0.5)
    M["letters"] = principled("KNOY2_Letters_BrushedAluminium", (0.8, 0.8, 0.82), 0.28, 1.0)
    M["limestone"] = principled("KNOY2_Limestone_Cap", (0.53, 0.52, 0.54), 0.75)
    # r02: pale porch / recess soffit (p38, featured); r01 had a dark grey soffit
    M["soffit"] = principled("KNOY2_Soffit_Pale", (0.55, 0.54, 0.52), 0.8)
    # r02: medium blue lockers (psd 4198, about sRGB #3F6FAD; r01 review: r01 navy read too dark)
    M["locker"] = principled("KNOY2_Locker_Blue", (0.05, 0.16, 0.42), 0.45, 0.3)
    M["bench_top"] = principled("KNOY2_LabBench_EpoxyTop", (0.025, 0.025, 0.025), 0.35)
    M["cabinet"] = principled("KNOY2_LabCabinet_Beige", (0.55, 0.5, 0.42), 0.6)
    M["cmu"] = principled("KNOY2_CMU_Painted", (0.62, 0.6, 0.55), 0.9)
    M["door_metal"] = principled("KNOY2_Door_HollowMetal_Bronze", (0.06, 0.045, 0.03), 0.5, 0.4)
    M["overhead"] = principled("KNOY2_OverheadDoor_Grey", (0.55, 0.55, 0.53), 0.6, 0.3)
    M["soil"] = principled("KNOY2_Planter_Soil", (0.06, 0.045, 0.03), 1.0)
    M["pot"] = principled("KNOY2_Planter_Pot", (0.42, 0.38, 0.32), 0.8)
    M["flag_us"] = mat_flag_us()
    M["flag_in"] = principled("KNOY2_Flag_Indiana", (0.03, 0.05, 0.22), 0.9)
    M["ahu"] = principled("KNOY2_AHU_Galvanized", (0.5, 0.52, 0.53), 0.45, 0.6)
    M["wood"] = principled("KNOY2_Bench_Wood", (0.32, 0.2, 0.1), 0.6)
    M["chair"] = principled("KNOY2_Stool_Black", (0.03, 0.03, 0.03), 0.5)
    M["desk"] = principled("KNOY2_Desk_Laminate", (0.45, 0.4, 0.33), 0.5)
    return M


# ================================================================= exterior
T = G.T_WALL
GS = G.GLASS_SET


def _uniq(vals):
    out = []
    for v in sorted(round(x, 4) for x in vals):
        if not out or v - out[-1] > 1e-4:
            out.append(v)
    return out


def grid_face(mb, us, zs, holes, to3d, mat_fn, normal):
    """Rectangle grid (u, z) minus rectangular holes (u0, u1, z0, z1)."""
    for i in range(len(us) - 1):
        ua, ub = us[i], us[i + 1]
        um = 0.5 * (ua + ub)
        for j in range(len(zs) - 1):
            za, zb = zs[j], zs[j + 1]
            zm = 0.5 * (za + zb)
            if any(h[0] < um < h[1] and h[2] < zm < h[3] for h in holes):
                continue
            mb.face([to3d(ua, za), to3d(ub, za), to3d(ub, zb), to3d(ua, zb)], mat_fn(zm),
                    uvs=[(ua, za), (ub, za), (ub, zb), (ua, zb)], normal=normal)


def face_axes(face):
    a, b = G.FACE_LINES[face]
    A, B = G.P[a], G.P[b]
    d = G.unit(G.sub(B, A))
    return A, d, G.n_in(d), G.n_out(d)


def fpt(A, d, ni, u, depth):
    """2D point on face line at u, depth metres inward."""
    return (A[0] + d[0] * u + ni[0] * depth, A[1] + d[1] * u + ni[1] * depth)


def slab2d(mb, A, d, ni, u0, u1, dep0, dep1, z0, z1, mat):
    """Box aligned with a face: u0..u1 along, dep0..dep1 inward, z0..z1."""
    poly = [fpt(A, d, ni, u0, dep0), fpt(A, d, ni, u1, dep0),
            fpt(A, d, ni, u1, dep1), fpt(A, d, ni, u0, dep1)]
    mb.prism(poly, z0, z1, mat)


def build_walls(coll, root):
    M = MATS
    ops = G.openings()
    pans = G.panels()
    mb = MB("KNOY2_Exterior_Brick_Walls")
    cop = MB("KNOY2_Parapet_Copings")
    nholes = 0
    for pan in pans:
        p, q, pi, qi, d = pan["p"], pan["q"], pan["pi"], pan["qi"], pan["d"]
        ni, no = G.n_in(d), G.n_out(d)
        zb, zt = pan["zb"], pan["zt"]
        if pan["face"] is None:
            u0, u1 = 0.0, G.length(G.sub(q, p))
        else:
            u0, u1 = pan["u0"], pan["u1"]
        ui0 = u0 + G.dot(G.sub(pi, p), d)
        ui1 = u0 + G.dot(G.sub(qi, p), d)
        holes = [h for h in G.holes_for_panel(pan, ops) if not h.get("inset")]  # r02: inset
        nholes += len(holes)                       # strips sit in the recessed wall (build_recess)

        def outer(u, z, p=p, d=d, u0=u0):
            return (p[0] + d[0] * (u - u0), p[1] + d[1] * (u - u0), z)

        def inner(u, z, p=p, d=d, u0=u0, ni=ni):
            return (p[0] + ni[0] * T + d[0] * (u - u0), p[1] + ni[1] * T + d[1] * (u - u0), z)

        ho = [(h["u0"], h["u1"], h["z0"], h["z1"]) for h in holes]
        hi = [(ui0 - 1.0 if h["clip_start"] else h["u0"], ui1 + 1.0 if h["clip_end"] else h["u1"],
               h["z0"], h["z1"]) for h in holes]
        # outer face
        us = _uniq([u0, u1] + [x for h in ho for x in (h[0], h[1]) if u0 < x < u1])
        zs = _uniq([zb, zt] + [x for h in ho for x in (h[2], h[3]) if zb < x < zt])
        grid_face(mb, us, zs, ho, outer, lambda zm: M["brick"], (no[0], no[1], 0))
        # inner face (paint below the roof line, brick on the parapet's back)
        rl = pan["roof_line"]
        us = _uniq([ui0, ui1] + [x for h in hi for x in (h[0], h[1]) if ui0 < x < ui1])
        zs = _uniq([zb, zt] + [x for h in hi for x in (h[2], h[3]) if zb < x < zt]
                   + ([rl] if rl is not None and zb < rl < zt else []))
        grid_face(mb, us, zs, hi, inner,
                  (lambda zm, rl=rl: M["brick"] if (rl is not None and zm > rl) else M["paint"]),
                  (ni[0], ni[1], 0))
        # end caps (skip clipped hole ranges)
        for (a2, b2, key, sgn) in ((p, pi, "clip_start", -1), (q, qi, "clip_end", 1)):
            cut = [(h["z0"], h["z1"]) for h in holes if h[key]]
            zz = _uniq([zb, zt] + [x for c in cut for x in c if zb < x < zt])
            for j in range(len(zz) - 1):
                zm = 0.5 * (zz[j] + zz[j + 1])
                if any(c[0] < zm < c[1] for c in cut):
                    continue
                mb.face([p3(a2, zz[j]), p3(b2, zz[j]), p3(b2, zz[j + 1]), p3(a2, zz[j + 1])],
                        M["brick"], normal=(d[0] * sgn, d[1] * sgn, 0))
        # reveals (head, sill, unclipped sides)
        for h in holes:
            if h["kind"] == "overhead" and h["z0"] <= zb + 1e-3:
                pass
            if h["kind"] == "recess":      # r02: build_recess makes the recess soffit and returns
                continue
            ua, ub = h["u0"], h["u1"]
            uia = ui0 if h["clip_start"] else ua
            uib = ui1 if h["clip_end"] else ub
            for z, nz in ((h["z1"], -1), (h["z0"], 1)):
                if z <= zb + 1e-4 or z >= zt - 1e-4:
                    continue
                mb.face([outer(ua, z), outer(ub, z), inner(uib, z), inner(uia, z)], M["brick"],
                        normal=(0, 0, nz))
            if not h["clip_start"]:
                mb.face([outer(ua, h["z0"]), inner(ua, h["z0"]), inner(ua, h["z1"]), outer(ua, h["z1"])],
                        M["brick"], normal=(d[0], d[1], 0))
            if not h["clip_end"]:
                mb.face([outer(ub, h["z0"]), inner(ub, h["z0"]), inner(ub, h["z1"]), outer(ub, h["z1"])],
                        M["brick"], normal=(-d[0], -d[1], 0))
        # coping on free tops
        if not pan["above"]:
            # r02 (research section 4): pale painted-metal coping ~0.17 m high on the 1-3 storey
            # east / NE terraces; dark bronze sheet-metal cap elsewhere (L4, R3_strip, penthouse,
            # tower; height 0.09 m and overhang are estimates)
            rin = G.roof_at(G.add(G.mul(G.add(p, q), 0.5), G.mul(ni, 0.3)))
            pale = rin is not None and rin[0] in ("R1_NE", "R2_terr", "R3_terrNE")
            hc, ov = (0.17, 0.04) if pale else (0.09, 0.01)

            def isect(base, e0, e1, d=d):
                x = G.line_intersect(base, d, e0, G.sub(e1, e0))
                return x if x is not None else base
            c = [isect(G.add(p, G.mul(no, ov)), p, pi), isect(G.add(q, G.mul(no, ov)), q, qi),
                 isect(G.add(qi, G.mul(ni, ov)), q, qi), isect(G.add(pi, G.mul(ni, ov)), p, pi)]
            cop.prism(c, zt - hc, zt + 0.02, M["coping"] if pale else M["cap_dark"])
    log("walls: %d panels, %d holes" % (len(pans), nholes))
    return [mb.build(coll, root), cop.build(coll, root)]


def corner_point(face_a, face_b, depth):
    """Intersection of the two faces' lines offset inward by depth."""
    A, d, ni, _ = face_axes(face_a)
    B, e, nj, _ = face_axes(face_b)
    return G.line_intersect(G.add(A, G.mul(ni, depth)), d, G.add(B, G.mul(nj, depth)), e)


def u_of(face, pt2):
    A, d, ni, _ = face_axes(face)
    return G.dot(G.sub(pt2, A), d)


def strip_ends(o, dep):
    """End points of a strip opening at a depth behind its face; corner strips end on the
    mitre with the neighbouring face."""
    A, d, ni, _ = face_axes(o["face"])
    a, b = fpt(A, d, ni, o["u0"], dep), fpt(A, d, ni, o["u1"], dep)
    if o.get("corner_start"):
        a = corner_point(o["corner_start"], o["face"], dep) or a
    if o.get("corner_end"):
        b = corner_point(o["face"], o["corner_end"], dep) or b
    return a, b


def build_louver(o, frame, doors):
    """r02 PH_S louver (ANSWER 9 (d), cam67 / cam68): dark backing, bronze frame, five
    horizontal blades."""
    M = MATS
    A, d, ni, _ = face_axes(o["face"])
    u0, u1, z0, z1 = o["u0"], o["u1"], o["z0"], o["z1"]
    slab2d(doors, A, d, ni, u0, u1, GS + 0.02, GS + 0.05, z0, z1, M["door_metal"])
    for (a, b, za, zb) in ((u0, u0 + 0.05, z0, z1), (u1 - 0.05, u1, z0, z1),
                           (u0, u1, z0, z0 + 0.05), (u0, u1, z1 - 0.05, z1)):
        slab2d(frame, A, d, ni, a, b, GS - 0.06, GS + 0.04, za, zb, M["bronze"])
    for k in range(1, 6):
        zz = z0 + (z1 - z0) * k / 6.0
        slab2d(frame, A, d, ni, u0 + 0.05, u1 - 0.05, GS - 0.05, GS, zz - 0.012, zz + 0.012,
               M["bronze"])


def build_alcove(o, glass, frame, doors, al):
    """r02 west entrance on W_N (ANSWER 9 (d); depth, soffit colour and sconce size are
    estimates): four dark-bronze leaves o['alcove'] behind the face under the brick lintel,
    brick side walls, pale soffit, walk-finish floor, centred square wall-pack above."""
    M = MATS
    A, d, ni, no = face_axes(o["face"])
    u0, u1, z0, z1 = o["u0"], o["u1"], o["z0"], o["z1"]
    dep, zc = o["alcove"], 3.46
    slab2d(al, A, d, ni, u0, u1, T, dep + 0.25, 0.0, z0 + 0.005, M["walk"])
    for (a, b) in ((u0 - 0.12, u0), (u1, u1 + 0.12)):
        slab2d(al, A, d, ni, a, b, T, dep + 0.40, z0, zc, M["brick"])
    slab2d(al, A, d, ni, u0, u1, T, dep + 0.40, z1, zc, M["soffit"])
    storefront(glass, frame, doors, A, d, ni, u0, u1, dep, z0 + 0.005, z1, 4, rail_z=None)
    um = 0.5 * (u0 + u1)
    slab2d(al, A, d, ni, um - 0.14, um + 0.14, -0.13, 0.0, 3.10, 3.40, M["bronze"])
    log("entrance alcove %s u %.2f..%.2f, depth %.2f, head %.2f (estimate)"
        % (o["face"], u0, u1, dep, z1))


def build_windows(coll, root):
    M = MATS
    glass = MB("KNOY2_Glazing_Glass")
    frame = MB("KNOY2_Glazing_Bronze_Frames")
    doors = MB("KNOY2_Doors_Exterior")
    apron = MB("KNOY2_Brick_Apron_SoldierCourses")
    al = MB("KNOY2_West_Entrance_Alcove")
    n_panes = n_apron = 0
    for o in G.openings():
        A, d, ni, no = face_axes(o["face"])
        u0, u1, z0, z1 = o["u0"], o["u1"], o["z0"], o["z1"]
        kind = o["kind"]
        if kind in ("porch", "recess"):          # build_entrance / build_recess
            continue
        if kind == "entrance":
            build_alcove(o, glass, frame, doors, al)
            continue
        if kind == "louver":
            build_louver(o, frame, doors)
            continue
        if kind in ("door", "overhead"):
            mat = M["overhead"] if kind == "overhead" else (
                M["door_tan"] if o.get("tan") else M["door_metal"])
            slab2d(doors, A, d, ni, u0, u1, GS - 0.02, GS + 0.02, z0, z1, mat)
            # frame
            for (ua, ub) in ((u0, u0 + 0.06), (u1 - 0.06, u1)):
                slab2d(frame, A, d, ni, ua, ub, GS - 0.06, GS + 0.04, z0, z1, M["bronze"])
            slab2d(frame, A, d, ni, u0, u1, GS - 0.06, GS + 0.04, z1 - 0.06, z1, M["bronze"])
            if kind == "overhead":
                for k in range(1, 6):
                    zz = z0 + (z1 - z0) * k / 6.0
                    slab2d(doors, A, d, ni, u0 + 0.06, u1 - 0.06, GS - 0.035, GS - 0.02, zz - 0.015,
                           zz + 0.015, mat)
            elif o["n"] >= 2:
                um = 0.5 * (u0 + u1)
                slab2d(frame, A, d, ni, um - 0.03, um + 0.03, GS - 0.05, GS + 0.03, z0, z1, M["bronze"])
            # small vision lite
            for k in range(o["n"]):
                la = u0 + (u1 - u0) * k / o["n"]
                lb = u0 + (u1 - u0) * (k + 1) / o["n"]
                if kind == "door" and lb - la > 0.6:
                    lm = 0.5 * (la + lb)
                    glass.face([p3(fpt(A, d, ni, lm - 0.12, GS - 0.025), z0 + 1.2),
                                p3(fpt(A, d, ni, lm + 0.12, GS - 0.025), z0 + 1.2),
                                p3(fpt(A, d, ni, lm + 0.12, GS - 0.025), z0 + 1.9),
                                p3(fpt(A, d, ni, lm - 0.12, GS - 0.025), z0 + 1.9)], M["glass"],
                               normal=(no[0], no[1], 0))
            continue
        # strip window at depth gd (inset strips sit in the ENT/SED recess): glass, bronze
        # frame and mullions, mitred sill flashing, soldier-course apron overlay
        ins = o.get("inset", 0.0)
        gd = ins + GS
        ga, gb = strip_ends(o, gd)
        ua_g, ub_g = u_of(o["face"], ga), u_of(o["face"], gb)
        nrm = (no[0], no[1], 0)
        glass.face([p3(ga, z0), p3(gb, z0), p3(gb, z1), p3(ga, z1)], M["glass"],
                   uvs=[(ua_g, z0), (ub_g, z0), (ub_g, z1), (ua_g, z1)], normal=nrm)
        fw, md = 0.07, 0.05
        slab2d(frame, A, d, ni, ua_g, ub_g, gd - md, gd + md, z1 - fw, z1, M["bronze"])
        slab2d(frame, A, d, ni, ua_g, ub_g, gd - md, gd + md, z0, z0 + fw, M["bronze"])
        if not o.get("corner_start"):
            slab2d(frame, A, d, ni, u0, u0 + fw, gd - md, gd + md, z0, z1, M["bronze"])
        else:
            frame.prism([(ga[0] - 0.05, ga[1] - 0.05), (ga[0] + 0.05, ga[1] - 0.05),
                         (ga[0] + 0.05, ga[1] + 0.05), (ga[0] - 0.05, ga[1] + 0.05)], z0, z1,
                        M["bronze"])
        if not o.get("corner_end"):
            slab2d(frame, A, d, ni, u1 - fw, u1, gd - md, gd + md, z0, z1, M["bronze"])
        n = max(1, o["n"])
        for k in range(1, n):
            um = u0 + (u1 - u0) * k / n
            slab2d(frame, A, d, ni, um - 0.03, um + 0.03, gd - md, gd + md, z0, z1, M["bronze"])
        n_panes += n
        # sill flashing 35 mm proud of the brick below, mitred at corner strips
        fa, fb = strip_ends(o, ins - 0.035)
        ia, ib = strip_ends(o, gd - md)
        frame.prism([fa, fb, ib, ia], z0 - 0.02, z0 + 0.005, M["bronze"])
        # apron below the sill (research: soldier 0.203 / two stretchers 0.135 / soldier 0.203)
        sa, sb = strip_ends(o, ins - 0.003)
        usa, usb = u_of(o["face"], sa), u_of(o["face"], sb)
        for (za, zb) in ((z0 - G.APRON_H, z0 - G.APRON_H + 0.203), (z0 - 0.203, z0)):
            apron.face([p3(sa, za), p3(sb, za), p3(sb, zb), p3(sa, zb)], M["soldier"],
                       uvs=[(usa, za), (usb, za), (usb, zb), (usa, zb)], normal=nrm)
            n_apron += 1
    log("windows: %d strip panes, %d soldier-course bands" % (n_panes, n_apron))
    return [glass.build(coll, root), frame.build(coll, root), doors.build(coll, root),
            apron.build(coll, root), al.build(coll, root)]


def bar3(mb, a, b, w, h, mat):
    """Box from 3D point a to b: width w horizontal-perpendicular, height h."""
    dx, dy = b[0] - a[0], b[1] - a[1]
    L = math.hypot(dx, dy)
    if L < 1e-6:
        px, py = w / 2.0, 0.0
    else:
        px, py = -dy / L * w / 2.0, dx / L * w / 2.0
    lo = [(a[0] - px, a[1] - py, a[2]), (b[0] - px, b[1] - py, b[2]),
          (b[0] + px, b[1] + py, b[2]), (a[0] + px, a[1] + py, a[2])]
    hi = [(x, y, z + h) for (x, y, z) in lo]
    mb.face(lo[::-1], mat, normal=(0, 0, -1))
    mb.face(hi, mat, normal=(0, 0, 1))
    for i in range(4):
        j = (i + 1) % 4
        c = ((lo[i][0] + lo[j][0]) / 2 - (a[0] + b[0]) / 2, (lo[i][1] + lo[j][1]) / 2 - (a[1] + b[1]) / 2, 0)
        mb.face([lo[i], lo[j], hi[j], hi[i]], mat, normal=c)


def post(mb, x, y, z0, z1, s, mat):
    mb.box((x - s / 2, y - s / 2, z0), (x + s / 2, y + s / 2, z1), mat)


def tilted_panel(mb, x0, x1, ylo, zlo, yhi, zhi, th, mat_top, mat_back):
    """Panel tilted toward -Y (south): low edge (ylo, zlo), high edge (yhi, zhi)."""
    top = [(x0, ylo, zlo), (x1, ylo, zlo), (x1, yhi, zhi), (x0, yhi, zhi)]
    bot = [(x, y, z - th) for (x, y, z) in top]
    mb.face(top, mat_top, uvs=[(0, 0), (1, 0), (1, 1), (0, 1)], normal=(0, -(zhi - zlo), (yhi - ylo)))
    mb.face(bot[::-1], mat_back, normal=(0, (zhi - zlo), -(yhi - ylo)))
    for i in range(4):
        j = (i + 1) % 4
        mb.face([top[i], top[j], bot[j], bot[i]], mat_back)


def face_ladder(mb, face, uc, z0, z1, cz0, cz1, zr, mat, half=0.225, off=0.18, w=0.72, dep=0.70):
    """r02: caged fixed ladder outside a wall face (ANSWER 10): rails at uc +- half, off metres
    outside the face, from z0 to z1 with rungs every 0.3 m; a U-shaped cage (w wide, dep deep from
    the rail line) with three hoops from cz0 to cz1 and five vertical bars; walk-through posts at
    uc +- 0.325 from z1 - 0.6 up to zr that return over the parapet coping."""
    A, d, ni, no = face_axes(face)

    def p3(u, depth, z):
        x, y = fpt(A, d, ni, u, depth)
        return (x, y, z)
    for s in (-half, half):
        post(mb, *fpt(A, d, ni, uc + s, -off), z0, z1, 0.06, mat)
    z = z0 + 0.3
    while z < z1 - 0.15:
        bar3(mb, p3(uc - half, -off, z), p3(uc + half, -off, z), 0.025, 0.025, mat)
        z += 0.3
    r = w / 2.0
    zc = dep - r
    hoop = ([(uc - half, -off)] +
            [(uc - r * math.cos(math.pi * i / 4), -off - zc - r * math.sin(math.pi * i / 4)) for i in range(5)] +
            [(uc + half, -off)])
    for j in range(3):
        z = cz0 + (cz1 - cz0) * j / 2.0
        for i in range(len(hoop) - 1):
            bar3(mb, p3(*hoop[i], z), p3(*hoop[i + 1], z), 0.04, 0.05, mat)
    for (u, depth) in hoop[1:6]:
        post(mb, *fpt(A, d, ni, u, depth), cz0, cz1 + 0.05, 0.03, mat)
    for s in (-1.0, 1.0):
        x, y = fpt(A, d, ni, uc + 0.325 * s, -off)
        post(mb, x, y, z1 - 0.6, zr, 0.05, mat)
        bar3(mb, p3(uc + half * s, -off, z1 - 0.6), (x, y, z1 - 0.6), 0.04, 0.04, mat)
        bar3(mb, (x, y, zr - 0.05), p3(uc + 0.325 * s, T * 0.5 + 0.025, zr - 0.05), 0.05, 0.05, mat)
        post(mb, *fpt(A, d, ni, uc + 0.325 * s, T * 0.5), z1 + 0.02, zr - 0.05, 0.05, mat)


def storefront(gl, fr, dr, A, d, ni, ua, ub, dep, z0, zt, leaves, doors=None, rail_z=2.71,
               bar_z=1.45):
    """Bronze storefront: glass, rails, transom rail at rail_z (none when None), jambs and
    full-height mullions; push bars at bar_z on the door leaves (every leaf when doors is
    None)."""
    M = MATS
    no = G.n_out(d)
    gl.face([p3(fpt(A, d, ni, ua, dep), z0), p3(fpt(A, d, ni, ub, dep), z0),
             p3(fpt(A, d, ni, ub, dep), zt), p3(fpt(A, d, ni, ua, dep), zt)], M["glass"],
            normal=(no[0], no[1], 0))
    w = 0.06
    rails = [(ua, ub, z0, z0 + 0.10), (ua, ub, zt - w, zt), (ua, ua + w, z0, zt), (ub - w, ub, z0, zt)]
    if rail_z is not None:
        rails.append((ua, ub, rail_z, rail_z + 0.08))
    for (a, b, za, zb) in rails:
        slab2d(fr, A, d, ni, a, b, dep - 0.04, dep + 0.04, za, zb, M["bronze"])
    for k in range(1, leaves):
        um = ua + (ub - ua) * k / leaves
        slab2d(fr, A, d, ni, um - 0.04, um + 0.04, dep - 0.04, dep + 0.04, z0, zt, M["bronze"])
    for k in range(leaves):
        if doors is not None and k not in doors:
            continue
        a = ua + (ub - ua) * k / leaves
        b = ua + (ub - ua) * (k + 1) / leaves
        m = 0.5 * (a + b)
        # push bar
        slab2d(dr, A, d, ni, m - 0.30, m + 0.30, dep - 0.09, dep - 0.05, bar_z, bar_z + 0.04, M["alu"])


def porch_diag():
    """Diagonal porch wall: the CH_A faces continued beyond v23 to the storefront line.
    Returns (outer point, inner point, inner mitre point at v23, direction into the plan,
    CH_A inward normal)."""
    A, d, ni, _ = face_axes("ENT")
    v23 = G.P["v23"]
    _, dc, nic, _ = face_axes("CH_A")
    back = (-dc[0], -dc[1])
    base = fpt(A, d, ni, 0.0, G.STORE_DEP)
    x_o = G.line_intersect(v23, back, base, d)
    x_i = G.line_intersect(G.add(v23, G.mul(nic, T)), back, base, d)
    return x_o, x_i, corner_point("ENT", "CH_A", T), back, nic


def build_entrance(coll, root):
    """r02 porch (research Round 3, ANSWERS 7-9; p38 projective reading about +-0.2 m): paving
    under the fascia from u 5.73 to the v23 corner (no pier), north cheek wall, storefront at
    STORE_DEP ending on the diagonal brick wall that continues CH_A beyond v23, pale soffit
    and edge trim; ADA plaque position and the four limestone seats are estimates."""
    M = MATS
    A, d, ni, no = face_axes("ENT")
    pu0, pu1 = G.porch_u()
    sd, zs, f1 = G.STORE_DEP, G.FASCIA_Z[0], G.FFL[1]
    ex = MB("KNOY2_Entrance_Porch")
    gl = MB("KNOY2_Entrance_Storefront_Glass")
    fr = MB("KNOY2_Entrance_Storefront_Frames")
    v23 = G.P["v23"]
    x_o, x_i, p_i, back, nic = porch_diag()
    uxo = u_of("ENT", x_o)
    # paving / soffit outline: its diagonal edge runs 0.01 m inside the diagonal wall
    q0 = G.add(v23, G.mul(nic, 0.01))
    trap = [fpt(A, d, ni, pu0, -0.01), G.line_intersect(q0, back, fpt(A, d, ni, 0.0, -0.01), d),
            G.line_intersect(q0, back, fpt(A, d, ni, 0.0, sd), d), fpt(A, d, ni, pu0, sd)]
    ex.prism(trap, 0.0, f1 + 0.005, M["paver"])
    ex.face([p3(q, zs - 0.005) for q in trap], M["soffit"], normal=(0, 0, -1))
    slab2d(ex, A, d, ni, pu0 - 0.30, pu0, T, sd, f1, zs, M["brick"])          # north cheek wall
    ex.prism([v23, x_o, x_i, p_i], 0.0, zs, M["brick"])                     # diagonal wall
    slab2d(ex, A, d, ni, pu0 - 0.02, pu1, -0.02, 0.06, zs - 0.05, zs + 0.005, M["coping"])
    slab2d(ex, A, d, ni, pu0, pu0 + 0.015, 2.05, 2.35, 1.35, 1.65, M["ada_blue"])
    for s in (0.85, 1.6, 2.35, 3.1):                       # limestone seats along the diagonal
        c = G.add(G.add(v23, G.mul(back, s)), G.mul(nic, -0.35))
        ex.oriented_box(G.add(c, G.mul(back, -0.225)), G.add(c, G.mul(back, 0.225)), 0.225,
                        f1 + 0.005, f1 + 0.455, M["limestone"])
    # six bays of ~0.88 m: sidelite | double door | double door | sidelite, 6-lite transom
    nb, dk = 6, (1, 2, 3, 4)
    bw = (uxo - pu0) / nb
    storefront(gl, fr, fr, A, d, ni, pu0, uxo, sd, f1 + 0.005, zs, nb, doors=dk, rail_z=2.60)
    va, vb = pu0 + dk[0] * bw, pu0 + (dk[-1] + 1) * bw
    storefront(gl, fr, fr, A, d, ni, va, vb, 4.55, f1 + 0.005, 3.0, 4)    # inner vestibule doors
    slab2d(ex, A, d, ni, va, vb, 4.55, 4.75, 3.0, 3.44, M["paint"])
    for (a, b) in ((va - 0.15, va), (vb, vb + 0.15)):        # vestibule side walls
        slab2d(ex, A, d, ni, a, b, sd + 0.04, 4.75, f1, 3.44, M["paint"])
    log("entrance: porch u %.2f..%.2f, storefront %.2f..%.2f (%d bays of %.2f m), vestibule "
        "u %.2f..%.2f, diagonal to (%.2f, %.2f), walk axis u %.2f"
        % (pu0, pu1, pu0, uxo, nb, bw, va, vb, x_o[0], x_o[1], G.ramp_u()))
    return [ex.build(coll, root), gl.build(coll, root), fr.build(coll, root)]


def build_recess(coll, root):
    """r02 ENT/SED L1 recess (research Round 3: glass about 0.45-0.60 m behind the fascia;
    RECESS_DEP is the mean reading): back wall with the strip opening, returns closing the
    wall ends, jambs, pale soffit under the fascia, walk-finish floor."""
    M = MATS
    rd, zs, zb = G.RECESS_DEP, G.FASCIA_Z[0], -0.05
    st = next(o for o in G.openings() if o["face"] == "SED" and o.get("inset"))
    zl, zh = st["z0"], st["z1"]
    As, ds, nis, _ = face_axes("SED")
    Ae, de, nie, _ = face_axes("ENT")

    def S(dep):
        return fpt(As, ds, nis, G.RECESS_SED_U0, dep)

    def E(dep):
        return fpt(Ae, de, nie, G.RECESS_ENT_U1, dep)

    def C(dep):
        return corner_point("SED", "ENT", dep)
    mb = MB("KNOY2_Recess_Walls_Soffit")
    back = [S(rd), C(rd), E(rd), E(rd + T), C(rd + T), S(rd + T)]
    mb.prism(back, zb, zl, M["brick"])
    mb.prism(back, zh, zs, M["brick"])
    for (Q, dn) in ((S, ds), (E, (-de[0], -de[1]))):
        mb.face([p3(Q(0.0), zb), p3(Q(rd), zb), p3(Q(rd), zs), p3(Q(0.0), zs)], M["brick"],
                normal=(dn[0], dn[1], 0))                                    # return
        mb.face([p3(Q(rd), zl), p3(Q(rd + T), zl), p3(Q(rd + T), zh), p3(Q(rd), zh)], M["brick"],
                normal=(dn[0], dn[1], 0))                                    # jamb
    v22 = G.P["v22"]
    mb.face([p3(S(0.0), zs), p3(v22, zs), p3(C(rd), zs), p3(S(rd), zs)], M["soffit"],
            normal=(0, 0, -1))
    mb.face([p3(v22, zs), p3(E(0.0), zs), p3(E(rd), zs), p3(C(rd), zs)], M["soffit"],
            normal=(0, 0, -1))
    mb.prism([S(0.0), v22, E(0.0), E(rd), C(rd), S(rd)], -0.05, 0.015, M["walk"])
    log("recess: depth %.2f, SED u %.2f.., ENT u ..%.2f, glass z %.2f..%.2f"
        % (rd, G.RECESS_SED_U0, G.RECESS_ENT_U1, zl, zh))
    return [mb.build(coll, root)]


# r02 sign layout, photo measurement (pixel reading of p38 through the projective map in
# build_knoy_hall_geometry.py at PORCH_U0; not a survey, about +-0.2 m): K left edge x 287.5
# -> u 11.39, Y right edge x 592.5 -> u 1.77 (length 9.62 m); caps 19 px of a 180.5 px
# fascia at the K (0.30 m) and 16 of 130.1 px at the Y (0.35 m); letter centres z 4.41 / 4.45
# on the 2.87 m fascia (z 3.40-6.27). r01 had 0.45 m caps squeezed to 7.4 m over the porch.
LETTER_CAP = 0.33        # cap height, m (mean of the two readings)
LETTER_LEN = 9.62        # sign length, m (tracking solved with TextCurve.space_character)
LETTER_U_K = 11.39       # u of the K's left (south) edge on ENT
LETTER_Z = 4.43          # z of the letter centre (mean of the two readings)


def _text_mesh(coll, text, font, spacing):
    """Evaluate a FONT curve (size 1, extrude 0.015, given character spacing) to a new mesh;
    returns (mesh, (xmin, ymin, xmax, ymax))."""
    cu = bpy.data.curves.new("KNOY2_tmp_sign", "FONT")
    cu.body = text
    cu.font = font
    cu.size = 1.0
    cu.extrude = 0.015
    cu.space_character = spacing
    ob = bpy.data.objects.new("KNOY2_tmp_sign", cu)
    coll.objects.link(ob)
    vl = scene_view_layer()
    vl.update()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(vl.depsgraph))
    bpy.data.objects.remove(ob)
    bpy.data.curves.remove(cu)
    xs = [v.co.x for v in me.vertices]
    ys = [v.co.y for v in me.vertices]
    return me, (min(xs), min(ys), max(xs), max(ys))


def build_letters(coll, root):
    text = "KNOY HALL OF TECHNOLOGY"
    fp = "C:/Windows/Fonts/times.ttf"
    if not os.path.exists(fp):
        raise RuntimeError("letters: font not found: %s" % fp)
    font = bpy.data.fonts.load(fp)

    def width_at(sp):
        me, bb = _text_mesh(coll, text, font, sp)
        s = LETTER_CAP / (bb[3] - bb[1])
        return me, bb, s, (bb[2] - bb[0]) * s

    sps, ws = [1.0, 2.0], []
    for sp in sps:
        me, bb, s, w = width_at(sp)
        bpy.data.meshes.remove(me)
        ws.append(w)
    w_nat = ws[0]
    for _ in range(4):                       # secant on the sign width
        sp = sps[-1] + (LETTER_LEN - ws[-1]) * (sps[-1] - sps[-2]) / (ws[-1] - ws[-2])
        me, bb, s, w = width_at(sp)
        if abs(w - LETTER_LEN) < 0.01:
            break
        bpy.data.meshes.remove(me)
        sps.append(sp)
        ws.append(w)
    else:
        raise RuntimeError("letters: spacing solve did not reach %.2f m (widths %s)" % (LETTER_LEN, ws))
    bpy.data.fonts.remove(font)
    cx, cy = 0.5 * (bb[0] + bb[2]), 0.5 * (bb[1] + bb[3])
    A, d, ni, no = face_axes("ENT")
    uc = LETTER_U_K - 0.5 * w
    c = fpt(A, d, ni, uc, -(0.02 + 0.015))
    xa = Vector((-d[0], -d[1], 0.0))          # reads south to north (u decreasing)
    ya = Vector((0.0, 0.0, 1.0))
    za = Vector((no[0], no[1], 0.0))
    Mx = Matrix(((xa.x * s, ya.x * s, za.x, c[0]), (xa.y * s, ya.y * s, za.y, c[1]),
                 (xa.z * s, ya.z * s, za.z, LETTER_Z), (0, 0, 0, 1)))
    me.transform(Mx @ Matrix.Translation((-cx, -cy, 0.0)))
    me.materials.clear()
    me.materials.append(MATS["letters"])
    me.name = "KNOY2_Entrance_Letters"
    o = bpy.data.objects.new("KNOY2_Entrance_Letters", me)
    coll.objects.link(o)
    o.parent = root
    log("letters: font times.ttf, cap %.2f m, length %.3f m (natural %.2f m, space_character %.3f), "
        "u %.2f..%.2f, z mid %.2f" % (LETTER_CAP, w, w_nat, sp, uc - 0.5 * w, uc + 0.5 * w, LETTER_Z))
    return [o]


RAMP_BEARING = 35.0     # approach walk heads SE from the porch, deg south of east (p38, HIST152, REA plan)


def hexa(m, pts, bots, tops, mat_side, mat_top):
    """Solid over a convex plan polygon with per-vertex bottom and top heights."""
    bot = [(p[0], p[1], z) for p, z in zip(pts, bots)]
    tp = [(p[0], p[1], z) for p, z in zip(pts, tops)]
    m.face(tp, mat_top, normal=(0, 0, 1))
    m.face(bot[::-1], mat_side, normal=(0, 0, -1))
    cx = sum(p[0] for p in pts) / len(pts)
    cy = sum(p[1] for p in pts) / len(pts)
    for i in range(len(pts)):
        j = (i + 1) % len(pts)
        m.face([bot[i], bot[j], tp[j], tp[i]], mat_side,
               normal=((pts[i][0] + pts[j][0]) / 2 - cx, (pts[i][1] + pts[j][1]) / 2 - cy, 0))


def build_site(coll, root):
    """Approach walk (landing + gentle ramp) running SE from the porch, low brick walls with
    limestone caps and black pipe rails, planter, pot, stoops, canopy."""
    M = MATS
    mb = MB("KNOY2_Entrance_Ramp_And_Walls")
    rl = MB("KNOY2_Entrance_Pipe_Rails")
    f1 = G.FFL[1]
    A, d, ni, no = face_axes("ENT")
    P0 = fpt(A, d, ni, G.ramp_u(), 0.0)              # walk axis (r01 porch centre; r02 porch wider)
    th = math.radians(RAMP_BEARING)
    ax, ay = math.cos(th), -math.sin(th)           # along the walk, away from the porch
    bx, by = math.sin(th), math.cos(th)            # across it (+ = north-east side)
    an = ax * no[0] + ay * no[1]
    bn = bx * no[0] + by * no[1]

    def W(s, t):
        return (P0[0] + s * ax + t * bx, P0[1] + s * ay + t * by)

    def sf(t):                                      # s where the line t = const meets the ENT face
        return -t * bn / an
    hw, tw = 2.0, 0.30
    sl, sr, se = 3.0, 12.0, 12.5                   # landing end, ramp foot (1:20), wall end
    zf = 0.015

    def surf(s):
        return f1 if s <= sl else max(zf, f1 + (zf - f1) * (s - sl) / (sr - sl))

    def band(m, t0, t1, dz0, dz1, mat_side, mat_top, ground=False, s_end=se, eps=0.12):
        for sa, sb in ((None, sl), (sl, sr), (sr, s_end)):
            if sb <= (sa if sa is not None else -99.0):
                continue
            a0, a1 = (sf(t0) - eps / an, sf(t1) - eps / an) if sa is None else (sa, sa)
            pts = [W(a0, t0), W(sb, t0), W(sb, t1), W(a1, t1)]
            ss = [a0, sb, sb, a1]
            bots = [-0.05] * 4 if ground else [surf(s) + dz0 for s in ss]
            hexa(m, pts, bots, [surf(s) + dz1 for s in ss], mat_side, mat_top)
    band(mb, -hw, hw, 0.0, 0.0, M["walk"], M["walk"], ground=True)                  # walk slab
    for (t0, t1) in ((hw, hw + tw), (-hw - tw, -hw)):
        band(mb, t0, t1, 0.0, 0.47, M["brick"], M["brick"], ground=True)             # low brick wall
        band(mb, t0 - 0.04, t1 + 0.04, 0.47, 0.55, M["limestone"], M["limestone"],
             s_end=se + 0.04)                                                          # limestone cap
        tc = 0.5 * (t0 + t1)
        s0, s1 = sf(tc) + 0.25, se - 0.15
        for sa, sb in ((s0, sl), (sl, sr), (sr, s1)):
            pa, pb = W(sa, tc), W(sb, tc)
            bar3(rl, (pa[0], pa[1], surf(sa) + 0.955), (pb[0], pb[1], surf(sb) + 0.955), 0.045, 0.045,
                 M["rail"])
        n = max(1, int(math.ceil((s1 - s0) / 1.5)))
        for k in range(n + 1):
            s = s0 + (s1 - s0) * k / n
            p = W(s, tc)
            post(rl, p[0], p[1], surf(s) + 0.55, surf(s) + 1.0, 0.045, M["rail"])
    log("site: walk bearing %.0f deg, walk axis at the face (%.2f, %.2f), walls end at (%.2f, %.2f) / (%.2f, %.2f)" %
        ((RAMP_BEARING,) + tuple(P0) + W(se, hw + tw) + W(se, -hw - tw)))
    # brick planter, and the round concrete pot beside the walk near the porch (p38)
    mb.prism([(13.0, -7.5), (15.5, -7.5), (15.5, -5.5), (13.0, -5.5)], -0.05, 0.6, M["brick"],
             mat_top=M["limestone"])
    mb.box((13.2, -7.3, 0.6), (15.3, -5.7, 0.62), M["soil"])
    pc = W(1.0, hw + tw + 0.75)
    mb.cylinder(pc, 0.6, -0.05, 0.62, M["pot"], seg=20)
    mb.cylinder(pc, 0.54, 0.60, 0.63, M["soil"], seg=20)
    # stoops at the ground-floor doors and the west entrance (r02: roof doors get none),
    # canopy at the NW door
    for o in G.openings():
        if o["k"] != 1 or o["kind"] not in ("door", "entrance"):
            continue
        A, d, ni, no = face_axes(o["face"])
        u0, u1 = o["u0"] - 0.5, o["u1"] + 0.5
        slab2d(mb, A, d, ni, u0, u1, -1.5, 0.01, -0.05, o["z0"] - 0.005, M["walk"])
        slab2d(mb, A, d, ni, u0, u1, -1.8, -1.5, -0.05, 0.30, M["walk"])
        slab2d(mb, A, d, ni, u0, u1, -2.1, -1.8, -0.05, 0.15, M["walk"])
        if o.get("canopy"):
            slab2d(mb, A, d, ni, o["u0"] - 0.5, o["u1"] + 0.5, -1.2, 0.0, 3.0, 3.15, M["bronze"])
    # r02 west entrance (ANSWER 9 (d)): paved walk along W_N and five precast seats
    # 0.55 x 0.55 x 0.45 north of the doors (walk width and seat spacing are estimates)
    A, d, ni, no = face_axes("W_N")
    ent = next(o for o in G.openings() if o["kind"] == "entrance")
    slab2d(mb, A, d, ni, 0.0, G.face_len("W_N") + 0.3, -2.4, 0.0, -0.05, 0.015, M["walk"])
    for i in range(5):
        ua = ent["u1"] + 1.0 + 1.5 * i
        slab2d(mb, A, d, ni, ua, ua + 0.55, -2.95, -2.40, -0.05, 0.45, M["concrete"])
    log("site: west walk and 5 seats from u %.2f on W_N" % (ent["u1"] + 1.0))
    return [mb.build(coll, root), rl.build(coll, root)]


def build_roofs(coll, root):
    M = MATS
    mb = MB("KNOY2_Roof_Slabs_Membrane")
    for name, k, names, key in G.ROOFS:
        poly = G.roof_slab_polygon(name)
        top = G.ROOF_Z[key]
        bot = top - 0.45 if k == 5 else min(top - 0.3, G.FFL[k + 1] - 0.3)
        mb.prism(poly, bot, top, M["concrete"], mat_top=M["membrane"], mat_bot=M["concrete"])
    return [mb.build(coll, root)]


def build_roof_equipment(coll, root):
    M = MATS
    r4 = G.ROOF_Z[4]
    pv = MB("KNOY2_Roof_PV_28_Modules")
    rk = MB("KNOY2_Roof_PV_AFrame_Racking")
    th = MB("KNOY2_Roof_SolarThermal_And_Pavers")
    eq = MB("KNOY2_Roof_Mechanical_Units")
    # PV: 14 x 2 modules (1.0 x 1.65, long side up the slope), 50 deg, south facing
    tilt = math.radians(50.0)
    run, rise = 1.65 * math.cos(tilt), 1.65 * math.sin(tilt)
    y0, z0 = -42.0, r4 + 0.50
    for c in range(14):
        x0 = -5.8 + c * 1.0 + 0.01
        for r in range(2):
            tilted_panel(pv, x0, x0 + 0.98, y0 + r * run + 0.01, z0 + r * rise + 0.008,
                         y0 + (r + 1) * run - 0.01, z0 + (r + 1) * rise - 0.008, 0.04, M["pv"], M["alu"])
    yt, zt = y0 + 2 * run, z0 + 2 * rise
    for k in range(8):
        x = -5.8 + 14.0 * k / 7.0
        x = min(max(x, -5.75), 8.15)
        bar3(rk, (x, y0 + 0.1, r4), (x, y0 + 0.1, r4 + 0.001), 0.06, z0 - r4 - 0.04, M["alu"])
        bar3(rk, (x, yt - 0.1, r4), (x, yt - 0.1, r4 + 0.001), 0.06, zt - r4 - 0.06, M["alu"])
        bar3(rk, (x, y0 - 0.2, r4), (x, yt + 0.2, r4), 0.08, 0.06, M["alu"])
        bar3(rk, (x, y0 + 0.1, r4 + 0.06), (x, yt - 0.1, zt - 0.6), 0.05, 0.05, M["alu"])
        bar3(rk, (x, y0, z0 - 0.06), (x, yt, zt - 0.06), 0.06, 0.05, M["alu"])
    for yy, zz in ((y0 + 0.3 * run, z0 + 0.3 * rise), (y0 + 1.7 * run, z0 + 1.7 * rise)):
        bar3(rk, (-5.8, yy, zz - 0.10), (8.2, yy, zz - 0.10), 0.05, 0.05, M["alu"])
    # solar thermal: 8 collectors 1.2 x 2.4 at 35 deg, on pavers
    t2 = math.radians(35.0)
    run2, rise2 = 2.4 * math.cos(t2), 2.4 * math.sin(t2)
    th.box((-5.0, -39.4, r4), (8.6, -35.6, r4 + 0.05), M["paver"])
    for c in range(8):
        x0 = -4.0 + c * 1.5
        tilted_panel(th, x0, x0 + 1.2, -38.6, r4 + 0.35, -38.6 + run2, r4 + 0.35 + rise2, 0.08,
                     M["thermal"], M["alu"])
        for xx in (x0 + 0.1, x0 + 1.1):
            post(th, xx, -38.5, r4 + 0.05, r4 + 0.35, 0.05, M["alu"])
            post(th, xx, -38.6 + run2 - 0.1, r4 + 0.05, r4 + 0.35 + rise2 - 0.1, 0.05, M["alu"])
    # rooftop units (estimates from orthophotos) and the small white unit on R1_NE
    for (cx, cy, sx, sy, h) in ((1.5, -24.5, 3.0, 1.8, 1.4), (6.0, -24.5, 3.0, 1.8, 1.4),
                                (-12.4, 16.0, 2.5, 1.6, 1.3)):
        eq.box((cx - sx / 2, cy - sy / 2, r4), (cx + sx / 2, cy + sy / 2, r4 + h), M["rtu"])
        eq.box((cx - sx / 2 + 0.2, cy - sy / 2 + 0.2, r4 + h), (cx - 0.1, cy + sy / 2 - 0.2, r4 + h + 0.25),
               M["rtu"])
    r1 = G.ROOF_Z[1]
    eq.box((7.0, 0.4, r1), (8.2, 1.3, r1 + 1.0), M["white_unit"])
    # r02 items from ANSWER 9 (d) (cam67 / cam68; sizes and positions are estimates): curved
    # galvanized exhaust hood on R4_south, exhaust duct in front of the RS4S_e door and four
    # white curbs on R3, caged ladder up the PH_S wall west of the louver
    gx = MB("KNOY2_Roof_Hood_Duct_Curbs_Ladder")
    hx0, hx1, hy, hr, hz = -6.5, -4.8, -6.0, 0.6, r4 + 0.9
    gx.box((hx0, hy - hr, r4), (hx1, hy + hr, hz), M["ahu"])
    arc = [(hy + hr * math.cos(math.pi * i / 8), hz + hr * math.sin(math.pi * i / 8)) for i in range(9)]
    for i in range(8):
        am = math.pi * (i + 0.5) / 8
        (ya, za), (yb, zb) = arc[i], arc[i + 1]
        gx.face([(hx0, ya, za), (hx1, ya, za), (hx1, yb, zb), (hx0, yb, zb)], M["ahu"],
                normal=(0, math.cos(am), math.sin(am)))
    for (xx, nx) in ((hx0, -1), (hx1, 1)):
        gx.face([(xx, y_, z_) for (y_, z_) in arc], M["ahu"], normal=(nx, 0, 0))
    r3 = G.ROOF_Z[3]
    gx.cylinder((-10.2, -39.0), 0.35, r3, r3 + 3.2, M["alu"], seg=16)
    for cy in (-43.0, -33.0, -26.0, -20.0):
        gx.box((-12.75, cy - 0.6, r3), (-11.55, cy + 0.6, r3 + 0.5), M["white_unit"])
    ly, lt = -3.93, 24.2
    for lx in (-9.75, -9.25):
        post(gx, lx, ly, r4, lt, 0.06, M["ahu"])
    z = r4 + 0.3
    while z < lt - 0.15:
        bar3(gx, (-9.75, ly, z), (-9.25, ly, z), 0.025, 0.025, M["ahu"])
        z += 0.3
    hoop = [(-9.5 + 0.36 * math.cos(math.pi * i / 4), ly - 0.36 * math.sin(math.pi * i / 4))
            for i in range(5)]
    z = 21.0
    while z < lt - 0.1:
        for i in range(4):
            bar3(gx, (hoop[i][0], hoop[i][1], z), (hoop[i + 1][0], hoop[i + 1][1], z), 0.04, 0.05,
                 M["ahu"])
        z += 0.6
    for (cx, cy) in hoop[1:4]:
        post(gx, cx, cy, 21.0, lt, 0.03, M["ahu"])
    # r02 (ANSWER 10, research README section 6): caged galvanized ladder on the tower's NE face
    # from the R4_north roof to the parapet, and the small sconce over the TW_sw_10 door (sizes
    # are estimates)
    face_ladder(gx, "TW_13_ne", 3.8, r4, G.PARAPET_Z[5], 20.9, 24.5, 24.52, M["ahu"])
    A, d, ni, no = face_axes("TW_sw_10")
    slab2d(gx, A, d, ni, 2.48, 2.72, -0.13, 0.0, 21.15, 21.45, M["bronze"])
    # flagpole and flags on the tower roof
    fx, fy = G.FLAG_XY
    r5 = G.ROOF_Z[5]
    eq.cylinder((fx, fy), 0.06, r5, G.FLAG_TOP, M["alu"], seg=10)
    eq.box((fx - 0.08, fy - 0.08, G.FLAG_TOP), (fx + 0.08, fy + 0.08, G.FLAG_TOP + 0.16), M["alu"])
    fl = MB("KNOY2_Flags_US_Indiana")
    for (zt2, mat) in ((G.FLAG_TOP - 0.25, M["flag_us"]), (G.FLAG_TOP - 1.35, M["flag_in"])):
        a, b = fx + 0.06, fx + 0.06 + 1.5
        fl.face([(a, fy, zt2 - 0.85), (b, fy - 0.05, zt2 - 0.88), (b, fy - 0.05, zt2 - 0.03), (a, fy, zt2)],
                mat, uvs=[(0, 0), (1, 0), (1, 1), (0, 1)], normal=(0, -1, 0))
    return [pv.build(coll, root), rk.build(coll, root), th.build(coll, root), eq.build(coll, root),
            fl.build(coll, root), gx.build(coll, root)]



# ===================================================== interior and assembly
import json  # noqa: E402
import numpy as np  # noqa: E402
from mathutils.geometry import tessellate_polygon  # noqa: E402

SCENE_NAME = "Building_knoy_hall"
INFO = {"deleted": [], "missing": [], "orphaned_children": [], "dropped": [], "warnings": [],
        "replaced": [], "created": [], "counts": {}, "old_ffl": {}, "partition_stats": {},
        "untouched": [], "holes": []}
DELETE_NAMES = [
    "KNOY_Exterior_Masonry_Walls", "KNOY_Fenestration_Ribbon_Glass",
    "KNOY_Fenestration_Bronze_Mullions", "KNOY_Facade_Brick_Spandrels_R17",
    "KNOY_Entrances_And_Canopies", "KNOY_Roof_Mechanical_Penthouse",
    "KNOY_Roof_PV_28Panel_Array_R6", "KNOY_Roof_PV_Racking_R6", "KNOY_Entrance_Sign_Lettering",
]
DELETE_PATTERNS = [r"^KNOY_FloorSlab_"]
KEEP_NAMES = ["KNOY_Footprint_Reference_Wire", "KNOY_Plaza_Paving_And_Site"]
def _ent_rect(u0, u1, dep0, dep1, m):
    """Plan AABB (x0, y0, x1, y1) of an ENT-aligned box u0..u1 by dep0..dep1, grown by m."""
    A, d, ni, _ = face_axes("ENT")
    ps = [fpt(A, d, ni, u, dp) for u in (u0, u1) for dp in (dep0, dep1)]
    return (min(p[0] for p in ps) - m, min(p[1] for p in ps) - m,
            max(p[0] for p in ps) + m, max(p[1] for p in ps) + m)


_PO = G.porch_u()       # r02: rects follow the porch (r01 had fixed values for the 4.6 m porch)
LOBBY_RECT = _ent_rect(_PO[0] - 0.3, _PO[1] + 0.3, 0.0, 9.0, 0.05)  # porch, vestibule, lobby
# r02: passenger lift 2E01 measured on the Gateway 2018 p24 level-2 plan (p24_core_extract.py, 4-anchor
# fit, residuals 0.18-0.22 m): x -9.14..-6.98, y -0.80..2.15, door on the west (corridor) face. The north
# edge is pulled in to y 1.80 (estimate) so the NE corner stays behind the 0.40 m L4 wall of the D face.
ELEV_RECT = (-9.14, -0.80, -6.98, 1.80)
ELEV_DOOR_YC, ELEV_DOOR_HW = 0.78, 0.53                  # west door centre and half width (p24)
ELEV_FRONT = (-10.0, 0.03, -9.14, 1.53)                  # lift lobby in front of the door: no partitions
ELEV_HOLE = (ELEV_RECT[0] + 0.17, ELEV_RECT[1] + 0.17, ELEV_RECT[2] - 0.17, ELEV_RECT[3] - 0.17)
# r02: stair 2S02 (core B) measured on p24: hall x -16.58..-12.33, y -2.31..3.15, entry door at the NE end
# of the east wall, floor landings north, mid landing south. The first-pass core-B flights are mapped onto
# it in world space, x' = a*x + b, y' = c*y + d (both axes mirrored, flights widened to 1.83 m).
B_HOLE = (-16.58, -2.31, -12.33, 3.15)
B_XF = (-1.63386, -35.834, -1.0, -2.313)
# r02: walls measured on p24 (same fit). The stair-B hall walls replace the first-pass trace inside
# HALL_CUT (L1-L4); the lift-core walls replace the first-pass core lines inside CORE_CUT (L2-L4).
HALL_CUT = (-16.8, -2.30, -12.20, 5.20)
CORE_CUT = (-9.7, -4.5, -2.3, 4.2)
SYMBOL_BOXES = ((-16.0, -16.0, -12.0, -7.0), (-10.0, -10.0, -8.7, -7.5))   # WC fixture X marks traced as walls
HALL_WALLS = [((-12.27, -2.42), (-12.27, 3.79), 0.20),     # east wall; entry door y 3.79..4.92 stays open
              ((-16.7, 5.035), (-12.17, 5.035), 0.23),     # north wall
              ((-16.7, -2.36), (-12.17, -2.36), 0.19)]     # south wall
CORE_WALLS = [((-9.90, -1.76), (-2.66, -1.655), 0.16),     # W1
              ((-9.86, -4.03), (-2.62, -3.925), 0.14),     # W2
              ((-9.10, 5.24), (-2.90, 5.335), 0.18),       # W3
              ((-2.90, -0.78), (-2.99, 5.245), 0.20),      # W4
              ((-9.90, -0.49), (-9.14, -0.49), 0.15),      # lift alcove, south side
              ((-10.0, ELEV_RECT[3] - 0.075), (-9.14, ELEV_RECT[3] - 0.075), 0.15),  # lift alcove, north side
              ((-9.90, -1.84), (-9.90, -0.42), 0.15),      # corridor wall south of the alcove
              ((-12.13, -6.45), (-12.17, -2.45), 0.12)]    # east wall of WC 299 (estimate)
W5 = ((-9.02, 5.0), (-2.87, -0.96), 0.22)                 # diagonal core wall under the L4 D face: L2-L3 only
PORCH_RECT = _ent_rect(_PO[0], _PO[1], 0.0, 2.8, 0.05)              # open porch (no troffers)
# r02: freight lift 2E02 (interior_layout.md lines 66 / 83; p24 level-2 plan): hoistway in the NW
# tower lobe v10-v11-v12-v13, open from L1 to the L5 overrun, door on the lobe's internal SE side
# (p24 door centre ~1.06 m from v10; the u range below is an estimate, +-0.2 m).
TOWER_LOBE = [G.P[n] for n in ("v10", "v11", "v12", "v13")]
HOIST_DOOR_U = (0.60, 1.80)


def inset_quad(pts, insets):
    """Polygon with each edge i (pts[i] -> pts[i+1]) moved insets[i] metres toward the centroid."""
    n = len(pts)
    c = (sum(p[0] for p in pts) / n, sum(p[1] for p in pts) / n)
    lines = []
    for i in range(n):
        a, b = pts[i], pts[(i + 1) % n]
        d = G.unit(G.sub(b, a))
        nl = G.n_in(d)
        if G.dot(nl, G.sub(c, a)) < 0:
            nl = G.mul(nl, -1.0)
        lines.append((G.add(a, G.mul(nl, insets[i])), d))
    out = []
    for i in range(n):
        x = G.line_intersect(lines[i - 1][0], lines[i - 1][1], lines[i][0], lines[i][1])
        if x is None:
            raise RuntimeError("inset_quad: parallel edges at vertex %d" % i)
        out.append(x)
    return out


TOWER_HOIST = inset_quad(TOWER_LOBE, (G.T_WALL + 0.05,) * 3 + (0.25,))
INSET_PART = 0.38
STAIR_HOLES = True
ROOT_OB = None
PART_RECTS = {}
PART_SEGS = {}
COL_RECTS = []
STAIR_RECTS = []
HANDLED = set()
I4 = Matrix.Identity(4)
URL_RX = re.compile(r"(https?://|www\.)", re.I)


def scene_view_layer():
    sc = bpy.data.scenes.get(SCENE_NAME)
    if sc is not None and len(sc.view_layers):
        return sc.view_layers[0]
    return bpy.context.view_layer


def _is_identity(m, tol=1e-6):
    for i in range(4):
        for j in range(4):
            if abs(m[i][j] - (1.0 if i == j else 0.0)) > tol:
                return False
    return True


def obj_matrix(ob):
    """World matrix without relying on a depsgraph update."""
    if ob.parent is None:
        return ob.matrix_basis.copy()
    if ROOT_OB is not None and ob.parent == ROOT_OB and ROOT_OB.parent is None:
        return ROOT_OB.matrix_basis @ ob.matrix_parent_inverse @ ob.matrix_basis
    return ob.matrix_world.copy()


def _np_matrix(m):
    return np.array([[m[i][j] for j in range(4)] for i in range(4)], dtype=np.float64)


def world_co(ob):
    me = ob.data
    n = len(me.vertices)
    a = np.empty(n * 3, dtype=np.float32)
    me.vertices.foreach_get("co", a)
    a = a.reshape(n, 3).astype(np.float64)
    M = _np_matrix(obj_matrix(ob))
    return a @ M[:3, :3].T + M[:3, 3]


def world_bbox(ob):
    if ob.type == "MESH" and len(ob.data.vertices):
        w = world_co(ob)
        return [[float(v) for v in w.min(axis=0)], [float(v) for v in w.max(axis=0)]]
    M = obj_matrix(ob)
    cs = [M @ Vector(c) for c in ob.bound_box]
    return [[min(c[i] for c in cs) for i in range(3)], [max(c[i] for c in cs) for i in range(3)]]


def bbox_centre2(bb):
    return (0.5 * (bb[0][0] + bb[1][0]), 0.5 * (bb[0][1] + bb[1][1]))


def _rbb(bb):
    return [[round(v, 3) for v in bb[0]], [round(v, 3) for v in bb[1]]]


def _write_json(path, data):
    d = os.path.dirname(path)
    if d:
        os.makedirs(d, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=1, default=str)


def write_inventory(path, coll):
    objs = []
    in_asset = {o.name for o in coll.all_objects}
    for ob in sorted(bpy.data.objects, key=lambda o: o.name):
        e = {"name": ob.name, "type": ob.type, "parent": ob.parent.name if ob.parent else None,
             "collections": [c.name for c in ob.users_collection], "in_asset": ob.name in in_asset,
             "parent_inverse_identity": _is_identity(ob.matrix_parent_inverse)}
        if ob.type == "MESH":
            me = ob.data
            e.update({"mesh": me.name, "mesh_users": me.users, "verts": len(me.vertices),
                      "faces": len(me.polygons),
                      "materials": [m.name if m else None for m in me.materials]})
        try:
            e["bbox"] = _rbb(world_bbox(ob))
        except Exception as ex:  # noqa: BLE001
            e["bbox_error"] = str(ex)
        props = {}
        for key in ob.keys():
            try:
                props[key] = str(ob[key])[:160]
            except Exception:  # noqa: BLE001
                pass
        if props:
            e["props"] = props
        objs.append(e)

    def ctree(c):
        return {"name": c.name, "objects": len(c.objects), "children": [ctree(ch) for ch in c.children]}
    data = {
        "file": bpy.data.filepath, "objects": objs,
        "scenes": [{"name": s.name, "tree": ctree(s.collection)} for s in bpy.data.scenes],
        "images": [{"name": im.name, "filepath": im.filepath, "packed": im.packed_file is not None,
                    "source": im.source, "users": im.users} for im in bpy.data.images],
        "libraries": [{"name": lb.name, "filepath": lb.filepath} for lb in bpy.data.libraries],
        "texts": [t.name for t in bpy.data.texts],
        "materials": len(bpy.data.materials), "meshes": len(bpy.data.meshes),
    }
    _write_json(path, data)
    log("inventory: %d objects -> %s" % (len(objs), path))


def flatten_to_root(coll, root):
    W = {}
    for ob in coll.all_objects:
        if ob != root:
            W[ob.name] = obj_matrix(ob)
    n = 0
    for ob in coll.all_objects:
        if ob == root:
            continue
        if ob.parent == root and _is_identity(ob.matrix_parent_inverse):
            continue
        ob.parent = root
        ob.matrix_parent_inverse = I4
        ob.matrix_basis = W[ob.name]
        n += 1
    log("flatten: %d objects re-parented to %s with identity parent inverse" % (n, root.name))
    return n


def measure_old_levels(coll):
    old = {1: 0.15, 2: OLD_FFL[2], 3: OLD_FFL[3], 4: OLD_FFL[4]}
    tops = {}
    for ob in coll.all_objects:
        m = re.match(r"^KNOY_FloorSlab_L(\d)", ob.name)
        if m and ob.type == "MESH" and len(ob.data.vertices):
            tops.setdefault(int(m.group(1)), []).append(float(world_co(ob)[:, 2].max()))
    for k, zs in tops.items():
        if k not in old:
            continue
        z = max(zs)
        if abs(z - old[k]) <= 0.3:
            old[k] = round(z, 4)
        else:
            INFO["warnings"].append("FloorSlab L%d top %.3f far from %.3f; constant kept" % (k, z, old[k]))
    INFO["old_ffl"] = {str(k): v for k, v in old.items()}
    INFO["old_slab_tops"] = {str(k): [round(z, 3) for z in zs] for k, zs in tops.items()}
    mins = {}
    for ob in coll.all_objects:
        m = re.match(r"^KNOY_L(\d)_(TypicalPlan_Door|PlanFixture)", ob.name)
        if m and ob.type == "MESH" and len(ob.data.vertices):
            k = int(m.group(1))
            mins[k] = min(mins.get(k, 1e9), float(world_co(ob)[:, 2].min()))
    INFO["door_fixture_min_z"] = {str(k): round(v, 3) for k, v in mins.items()}
    log("old levels:", INFO["old_ffl"], "door/fixture min z:", INFO["door_fixture_min_z"])
    return old


def delete_object(ob, reason):
    name = ob.name
    for ch in ob.children:
        INFO["orphaned_children"].append(ch.name)
    data = ob.data
    bpy.data.objects.remove(ob, do_unlink=True)
    if data is not None and getattr(data, "users", 1) == 0:
        try:
            if isinstance(data, bpy.types.Mesh):
                bpy.data.meshes.remove(data)
            elif isinstance(data, bpy.types.Curve):
                bpy.data.curves.remove(data)
        except Exception:  # noqa: BLE001
            pass
    INFO["deleted"].append({"name": name, "reason": reason})
    HANDLED.discard(name)


def delete_old_shell(coll):
    found = []
    for ob in list(coll.all_objects):
        nm = ob.name
        if nm in DELETE_NAMES or any(re.match(p, nm) for p in DELETE_PATTERNS):
            found.append(nm)
            delete_object(ob, "first-pass exterior shell, roof equipment, sign or slab; rebuilt in the second pass")
    INFO["missing"] += [nm for nm in DELETE_NAMES if nm not in found]
    log("deleted %d first-pass shell objects; names not found: %s" % (len(found), INFO["missing"]))


# ----------------------------------------------------------- 2D utilities
def in_rect(p, r, margin=0.0):
    return r[0] - margin <= p[0] <= r[2] + margin and r[1] - margin <= p[1] <= r[3] + margin


def rect4(r):
    return [(r[0], r[1]), (r[2], r[1]), (r[2], r[3]), (r[0], r[3])]


def grow_rect(r, m):
    return (r[0] - m, r[1] - m, r[2] + m, r[3] + m)


def shrink_rect(r, m):
    s = (r[0] + m, r[1] + m, r[2] - m, r[3] - m)
    return s if s[2] > s[0] and s[3] > s[1] else None


def poly_aabb(poly):
    xs = [p[0] for p in poly]
    ys = [p[1] for p in poly]
    return (min(xs), min(ys), max(xs), max(ys))


def aabb_overlap(a, b):
    return a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]


def convex_overlap(P, Q):
    """Separating-axis test for two convex polygons."""
    for poly in (P, Q):
        n = len(poly)
        for i in range(n):
            a, b = poly[i], poly[(i + 1) % n]
            ax = (a[1] - b[1], b[0] - a[0])
            pa = [G.dot(p, ax) for p in P]
            qa = [G.dot(q, ax) for q in Q]
            if max(pa) <= min(qa) + 1e-9 or max(qa) <= min(pa) + 1e-9:
                return False
    return True


_INSET_CACHE = {}


def inset_polys(k, dist):
    """Region k polygons offset inward by dist.  r02: on k = 1 the recessed edges
    (G.RECESSED_EDGES: ENT/SED recess, W_N alcove) get their depth added, with two vertices
    where collinear neighbours have different offsets (else G.offset_polygon semantics)."""
    key = (k, round(dist, 4))
    if key not in _INSET_CACHE:
        out = []
        for names in G.REGIONS.get(k, []):
            n = len(names)
            poly = G.pts(names)
            offs = [dist + (G.RECESSED_EDGES.get((names[i], names[(i + 1) % n]), 0.0)
                            if k == 1 else 0.0) for i in range(n)]
            res = []
            for i in range(n):
                a, b, c = poly[i - 1], poly[i], poly[(i + 1) % n]
                d1, d2 = G.unit(G.sub(b, a)), G.unit(G.sub(c, b))
                o1, o2 = offs[i - 1], offs[i]
                p1 = G.add(a, G.mul(G.n_in(d1), o1))
                p2 = G.add(b, G.mul(G.n_in(d2), o2))
                x = G.line_intersect(p1, d1, p2, d2)
                if x is not None and G.length(G.sub(x, p2)) <= 5.0:
                    res.append(x)
                elif abs(o1 - o2) > 1e-9:   # collinear neighbours with a recess step
                    res.append(G.add(b, G.mul(G.n_in(d1), o1)))
                    res.append(p2)
                else:
                    res.append(p2)
            out.append(res)
        _INSET_CACHE[key] = out
    return _INSET_CACHE[key]


def in_polys(p, polys):
    return any(G.point_in_poly(p, q) for q in polys)


def seg_dist(p, a, b):
    d = G.sub(b, a)
    L2 = G.dot(d, d)
    t = 0.0 if L2 < 1e-12 else max(0.0, min(1.0, G.dot(G.sub(p, a), d) / L2))
    return G.length(G.sub(p, G.add(a, G.mul(d, t))))


def clip_segment(a, b, polys):
    """Parts of segment a-b inside the union of the polygons."""
    d = G.sub(b, a)
    ivs = []
    for poly in polys:
        ts = [0.0, 1.0]
        n = len(poly)
        for i in range(n):
            c, e = poly[i], poly[(i + 1) % n]
            f = G.sub(e, c)
            den = G.cross(d, f)
            if abs(den) < 1e-12:
                continue
            ca = G.sub(c, a)
            t = G.cross(ca, f) / den
            s = G.cross(ca, d) / den
            if 0.0 < t < 1.0 and -1e-9 <= s <= 1.0 + 1e-9:
                ts.append(t)
        ts.sort()
        for i in range(len(ts) - 1):
            t0, t1 = ts[i], ts[i + 1]
            if t1 - t0 < 1e-9:
                continue
            if G.point_in_poly(G.add(a, G.mul(d, 0.5 * (t0 + t1))), poly):
                ivs.append([t0, t1])
    ivs.sort()
    merged = []
    for iv in ivs:
        if merged and iv[0] <= merged[-1][1] + 1e-9:
            merged[-1][1] = max(merged[-1][1], iv[1])
        else:
            merged.append(list(iv))
    return [(G.add(a, G.mul(d, t0)), G.add(a, G.mul(d, t1))) for t0, t1 in merged]


def seg_minus_rect(p, q, r):
    """Parts of segment p-q outside the axis-aligned rectangle r (Liang-Barsky)."""
    x0, y0, x1, y1 = r
    d = G.sub(q, p)
    t0, t1 = 0.0, 1.0
    for pk, qk in ((-d[0], p[0] - x0), (d[0], x1 - p[0]), (-d[1], p[1] - y0), (d[1], y1 - p[1])):
        if abs(pk) < 1e-12:
            if qk < 0:
                return [(p, q)]
        else:
            t = qk / pk
            if pk < 0:
                t0 = max(t0, t)
            else:
                t1 = min(t1, t)
    if t0 >= t1:
        return [(p, q)]
    out = []
    if t0 > 1e-9:
        out.append((p, G.add(p, G.mul(d, t0))))
    if t1 < 1.0 - 1e-9:
        out.append((G.add(p, G.mul(d, t1)), q))
    return out


def hugs_exterior(p, q, raw_polys, tol=1.2, ang=0.26):
    """True if piece p-q runs along a storey wall line (duplicate of the facade)."""
    d = G.sub(q, p)
    L = G.length(d)
    if L < 1e-6:
        return False
    u = G.mul(d, 1.0 / L)
    for poly in raw_polys:
        n = len(poly)
        for i in range(n):
            a, b = poly[i], poly[(i + 1) % n]
            e = G.sub(b, a)
            Le = G.length(e)
            if Le < 0.5:
                continue
            ue = G.mul(e, 1.0 / Le)
            if abs(G.cross(u, ue)) > math.sin(ang):
                continue
            if abs(G.cross(G.sub(p, a), ue)) > tol or abs(G.cross(G.sub(q, a), ue)) > tol:
                continue
            tp, tq = G.dot(G.sub(p, a), ue), G.dot(G.sub(q, a), ue)
            lo, hi = max(0.0, min(tp, tq)), min(Le, max(tp, tq))
            if hi - lo > 0.5 * L:
                return True
    return False


def hull2d(points):
    ps = sorted(set((round(p[0], 5), round(p[1], 5)) for p in points))
    if len(ps) <= 2:
        return ps

    def cr(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lower = []
    for p in ps:
        while len(lower) >= 2 and cr(lower[-2], lower[-1], p) <= 0:
            lower.pop()
        lower.append(p)
    upper = []
    for p in reversed(ps):
        while len(upper) >= 2 and cr(upper[-2], upper[-1], p) <= 0:
            upper.pop()
        upper.append(p)
    return lower[:-1] + upper[:-1]


def rect_fit(points):
    """Minimum-area rectangle -> (a, b, thickness): centreline along the long side."""
    h = hull2d(points)
    if len(h) < 2:
        return None
    if len(h) == 2:
        return h[0], h[1], 0.1
    best = None
    for i in range(len(h)):
        e = G.sub(h[(i + 1) % len(h)], h[i])
        if G.length(e) < 1e-6:
            continue
        u = G.unit(e)
        v = (-u[1], u[0])
        us = [G.dot(p, u) for p in h]
        vs = [G.dot(p, v) for p in h]
        area = (max(us) - min(us)) * (max(vs) - min(vs))
        if best is None or area < best[0]:
            best = (area, u, v, min(us), max(us), min(vs), max(vs))
    _, u, v, u0, u1, v0, v1 = best
    if u1 - u0 >= v1 - v0:
        vm = 0.5 * (v0 + v1)
        return G.add(G.mul(u, u0), G.mul(v, vm)), G.add(G.mul(u, u1), G.mul(v, vm)), v1 - v0
    um = 0.5 * (u0 + u1)
    return G.add(G.mul(v, v0), G.mul(u, um)), G.add(G.mul(v, v1), G.mul(u, um)), u1 - u0


def mesh_components(me):
    n = len(me.vertices)
    parent = list(range(n))

    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i
    ev = np.empty(len(me.edges) * 2, dtype=np.int32)
    me.edges.foreach_get("vertices", ev)
    for i in range(0, len(ev), 2):
        a, b = find(int(ev[i])), find(int(ev[i + 1]))
        if a != b:
            parent[a] = b
    groups = {}
    for i in range(n):
        groups.setdefault(find(i), []).append(i)
    return list(groups.values())


def mb_to_mesh(mb, name):
    me = bpy.data.meshes.new(name)
    me.from_pydata(mb.verts, [], mb.faces)
    for m in mb.mats:
        me.materials.append(m)
    me.polygons.foreach_set("material_index", mb.fmat)
    uvl = me.uv_layers.new(name="UVMap")
    flat = []
    for poly_uv in mb.fuv:
        for uv in poly_uv:
            flat.extend(uv)
    uvl.data.foreach_set("uv", flat)
    me.validate(clean_customdata=False)
    me.update()
    return me


def replace_mesh(ob, mb):
    if not mb.faces:
        return False
    old = ob.data
    me = mb_to_mesh(mb, ob.name + "__new")
    ob.data = me
    try:
        for s in ob.material_slots:
            s.link = "DATA"
    except Exception:  # noqa: BLE001
        pass
    if old is not None and old.users == 0:
        bpy.data.meshes.remove(old)
    me.name = ob.name
    ob.parent = ROOT_OB
    ob.matrix_parent_inverse = I4
    ob.matrix_basis = I4
    return True


# ------------------------------------------------------ first-pass interior
def _new_stats():
    return {"components": 0, "complex": 0, "complex_kept": 0, "complex_dropped": 0,
            "degenerate": 0, "short": 0, "hug": 0, "pieces": 0}


GLASS_CLEAR = 1.5      # r02 (r01 review: partitions 0.46-1.43 m behind the NW_9_10 / D glass)
GLASS_CUT = GLASS_CLEAR + 0.15   # cut depth: a connector there keeps its near face >= 1.5 m
_GLAZED = {}


def glazed_strips(k):
    """Strip windows of storey k as (face, A, d, ni, u0, u1, n), cached."""
    if k not in _GLAZED:
        out = []
        for o in G.openings():
            if o["kind"] == "strip" and o["k"] == k:
                A, d, ni, _ = face_axes(o["face"])
                out.append((o["face"], A, d, ni, o["u0"], o["u1"], o["n"]))
        _GLAZED[k] = out
    return _GLAZED[k]


def glass_fix(k, p, q):
    """r02: a storey-k partition end closer than GLASS_CLEAR to a strip window (within its
    u range +-0.3 m) is cut back to GLASS_CUT and joined to the glass by a wall square to the
    face on the nearest mullion, plus a connector along the face of at most half a pane, so no
    partition stands in front of a pane.  A wall with both ends in that band is dropped; one
    whose other end is shallow but beyond the strip is cut at the strip edge.
    Returns (segments, note); note is None when nothing changed."""
    for face, A, d, ni, u0, u1, n in glazed_strips(k):
        (ua, da) = (G.dot(G.sub(p, A), d), G.dot(G.sub(p, A), ni))
        (ub, db) = (G.dot(G.sub(q, A), d), G.dot(G.sub(q, A), ni))
        za = u0 - 0.3 <= ua <= u1 + 0.3 and -0.05 < da < GLASS_CLEAR
        zb = u0 - 0.3 <= ub <= u1 + 0.3 and -0.05 < db < GLASS_CLEAR
        if not (za or zb):
            continue
        if za and zb:
            return [], "%s: dropped (both ends within %.1f m of the glass)" % (face, GLASS_CLEAR)
        e, f, ue, uf, de, df = (p, q, ua, ub, da, db) if za else (q, p, ub, ua, db, da)
        if df < GLASS_CUT + 0.2:
            edge = u0 - 0.3 if uf < u0 - 0.3 else u1 + 0.3
            m = G.add(f, G.mul(G.sub(e, f), (edge - uf) / (ue - uf)))
            if G.length(G.sub(m, f)) < 0.2:
                return [], "%s: dropped (shallow, ends at the strip edge)" % face
            return [(f, m)], "%s: cut at the strip edge u %.2f" % (face, edge)
        m = G.add(f, G.mul(G.sub(e, f), (df - GLASS_CUT) / (df - de)))
        pitch = (u1 - u0) / n
        i = min(n, max(0, int(round((G.dot(G.sub(m, A), d) - u0) / pitch))))
        um = u0 + i * pitch
        m2, s = fpt(A, d, ni, um, GLASS_CUT), fpt(A, d, ni, um, INSET_PART)
        segs = [(a, b) for (a, b) in ((f, m), (m, m2), (m2, s)) if G.length(G.sub(b, a)) > 0.05]
        return segs, "%s: cut at %.2f m, square to the mullion at u %.2f" % (face, GLASS_CUT, um)
    return [(p, q)], None


def emit_wall(mb, k, p, q, hw, z0, z1, mat, label):
    """oriented_box + PART_RECTS / PART_SEGS bookkeeping; storeys 2-4 go through glass_fix."""
    segs, note = glass_fix(k, p, q) if k >= 2 else ([(p, q)], None)
    if note:
        INFO.setdefault("glass_fix", []).append([label, k, [round(c, 2) for c in p + q], note])
    for (a, b) in segs:
        mb.oriented_box(a, b, hw, z0, z1, mat)
        o = G.mul(G.n_in(G.unit(G.sub(b, a))), hw)
        PART_RECTS.setdefault(k, []).append([G.sub(a, o), G.sub(b, o), G.add(b, o), G.add(a, o)])
        PART_SEGS.setdefault(k, []).append((a, b, hw))
    return len(segs)


def keep_outside_studio(face):
    """Split legacy planar wall faces along the four sides of the studio opening."""
    for axis, bound, sign in ((0,-2.95,1),(0,3.60,-1),(1,-20.45,1),(1,-14,-1)):
        outer, inner = [], []
        for a,b in zip(face,face[1:]+face[:1]):
            da,db = sign*(a[axis]-bound),sign*(b[axis]-bound)
            if da*db < 0:
                t = da/(da-db)
                p = tuple(x+(y-x)*t for x,y in zip(a,b))
                inner.append(p)
                outer.append(p)
            if db >= 0:
                inner.append(b)
            if db <= 0:
                outer.append(b)
        if len(outer)>=3:
            yield outer
        if len(inner)<3 or len(outer)==len(face) and all(sign*(a[axis]-bound)<=0 for a in face):
            return
        face=inner


def rebuild_partitions_of(ob, k, z0, z1, polys, raw_polys, cuts, stats, drop=None):
    """Rebuild one first-pass partition object as clean wall boxes at the new
    level, clipped to the storey footprint and the cut rectangles."""
    me = ob.data
    mb = MB(ob.name)
    if me is None or not len(me.vertices):
        return mb
    W = world_co(ob)
    mat = next((m for m in me.materials if m is not None), MATS["paint"])
    comps = mesh_components(me)
    comp_of = np.empty(len(me.vertices), dtype=np.int64)
    for ci, comp in enumerate(comps):
        comp_of[comp] = ci
    polys_by_comp = {}
    for poly in me.polygons:
        polys_by_comp.setdefault(int(comp_of[poly.vertices[0]]), []).append(tuple(poly.vertices))
    for ci, comp in enumerate(comps):
        stats["components"] += 1
        P_ = W[comp]
        xy = [(float(x), float(y)) for x, y in P_[:, :2]]
        fit = rect_fit(xy)
        if fit is None:
            stats["degenerate"] += 1
            continue
        a, b, t = fit
        if drop is not None:
            why = drop(a, b)
            if why:
                stats["drop_" + why] = stats.get("drop_" + why, 0) + 1
                continue
        if len(comp) > 8:
            stats["complex"] += 1
            hull = hull2d(xy)
            ha = abs(G.signed_area(hull)) if len(hull) >= 3 else 0.0
            if ha < 0.8 * G.length(G.sub(b, a)) * max(t, 1e-6):
                c = (float(P_[:, 0].mean()), float(P_[:, 1].mean()))
                if all(in_polys(p, polys) for p in xy) and not any(in_rect(c, r) for r in cuts):
                    zmn, zmx = float(P_[:, 2].min()), float(P_[:, 2].max())
                    sc = (z1 - z0) / (zmx - zmn) if zmx - zmn > 1e-6 else 0.0
                    for pv in polys_by_comp.get(ci, []):
                        face = [(float(W[i, 0]), float(W[i, 1]), z0 + (float(W[i, 2]) - zmn) * sc)
                                for i in pv]
                        for piece in (keep_outside_studio(face) if k==3 and aabb_overlap(poly_aabb(xy),(-2.95,-20.45,3.60,-14.00)) else [face]):
                            mb.face(piece, mat)
                    PART_RECTS.setdefault(k, []).append(rect4(poly_aabb(xy)))
                    stats["complex_kept"] += 1
                else:
                    stats["complex_dropped"] += 1
                continue
        if G.length(G.sub(b, a)) < 0.05:
            stats["degenerate"] += 1
            continue
        hw = 0.5 * min(max(t, 0.08), 0.40)
        segs = clip_segment(a, b, polys)
        for r in cuts:
            rr = grow_rect(r, hw)
            nxt = []
            for (p, q) in segs:
                nxt.extend(seg_minus_rect(p, q, rr))
            segs = nxt
        for (p, q) in segs:
            if G.length(G.sub(q, p)) < 0.2:
                stats["short"] += 1
                continue
            if hugs_exterior(p, q, raw_polys):
                stats["hug"] += 1
                continue
            if emit_wall(mb, k, p, q, hw, z0, z1, mat, ob.name):
                stats["pieces"] += 1
    return mb


def drop_symbols(a, b):
    """r02: first-pass trace components that are plan symbols, not walls: WC fixture X marks and the
    old lift-core diagonals (orthogonal core walls are cut by CORE_CUT instead).  Components whose
    midpoint lies in the NW tower lobe are dropped too: the lobe is the open 2E02 hoistway."""
    if G.point_in_poly(G.mul(G.add(a, b), 0.5), TOWER_LOBE):
        return "hoistway"
    d = G.sub(b, a)
    ang = math.degrees(math.atan2(abs(d[1]), abs(d[0])))
    if min(ang, 90.0 - ang) <= 10.0:
        return None
    m = G.mul(G.add(a, b), 0.5)
    if any(in_rect(m, r) for r in SYMBOL_BOXES):
        return "symbol"
    if in_rect(m, CORE_CUT):
        return "core_diag"
    return None


def add_walls(mb, k, walls, z0, z1, mat, stats, min_len=0.6, cuts=()):
    """r02: walls measured on the p24 level-2 plan (or the L1 room estimates), clipped to the storey
    footprint (inset INSET_PART) and to the cut rectangles (grown by the half thickness)."""
    polys = inset_polys(k, INSET_PART)
    for a, b, t in walls:
        hw = 0.5 * t
        segs = clip_segment(a, b, polys)
        for r in cuts:
            rr = grow_rect(r, hw)
            segs = [s for (p, q) in segs for s in seg_minus_rect(p, q, rr)]
        for (p, q) in segs:
            if G.length(G.sub(q, p)) < min_len:
                stats["added_short"] = stats.get("added_short", 0) + 1
                continue
            if emit_wall(mb, k, p, q, hw, z0, z1, mat, mb.name):
                stats["added"] = stats.get("added", 0) + 1


def build_l1_rooms(coll, root, cuts, mat, stats):
    """r02 (r01 review: L1 sparse, no L1 doors): L1 room walls, door leaves and door headers from
    G.l1_rooms().  Estimates: Liu 2016 Fig. 3.19(d) and RESEARCH ANSWER 12 (G.L1_SOURCE)."""
    z0 = G.FFL[1]
    z1 = z0 + 3.02
    walls, doors = G.l1_rooms()
    wmb = MB("KNOY2_L1_Rooms_Walls")
    n0 = stats.get("added", 0)
    add_walls(wmb, 1, walls, z0, z1, mat, stats, min_len=0.25, cuts=cuts)
    n_walls = stats.get("added", 0) - n0
    dmat = bpy.data.materials.get("KNOY_Interior_Door_Neutral_Estimate")
    if dmat is None:
        dmat = MATS["door_tan"]
        INFO["warnings"].append("KNOY_Interior_Door_Neutral_Estimate missing: L1 doors use door_tan")
    dmb = MB("KNOY2_L1_Doors")
    polys = inset_polys(1, INSET_PART)
    placed = skipped = 0
    for c, d, w, t in doors:
        if not in_polys(c, polys) or any(in_rect(c, r, 0.5 * w) for r in cuts):
            skipped += 1
            continue
        a, b = G.sub(c, G.mul(d, 0.5 * w)), G.add(c, G.mul(d, 0.5 * w))
        dmb.oriented_box(a, b, 0.025, z0, z0 + 2.10, dmat)
        wmb.oriented_box(a, b, 0.5 * t, z0 + 2.12, z1, mat)
        placed += 1
    for mb in (wmb, dmb):
        if mb.faces:
            ob = mb.build(coll, root)
            HANDLED.add(ob.name)
            INFO["created"].append(ob.name)
    INFO["l1_rooms"] = {"walls_in": len(walls), "wall_pieces": n_walls, "doors_in": len(doors),
                        "doors_placed": placed, "doors_skipped": skipped, "source": G.L1_SOURCE}
    log("L1 rooms: %d wall pieces, %d doors placed, %d skipped" % (n_walls, placed, skipped))


def process_partitions(coll, root):
    out = {}
    polys = inset_polys(1, INSET_PART)
    raw = G.region_polys(1)
    cuts = [LOBBY_RECT, ELEV_RECT, ELEV_FRONT, HALL_CUT]
    for s in STAIR_RECTS:
        if s["k0"] == 1:
            r = shrink_rect(s["rect"], 0.3)
            if r:
                cuts.append(r)
    st = _new_stats()
    trace = sorted([o for o in coll.all_objects
                    if o.name.startswith("KNOY_Ground_TracePartition") and o.type == "MESH"],
                   key=lambda o: o.name)
    mat1 = next((m for o in trace for m in o.data.materials if m is not None), MATS["paint"])
    for ob in trace:
        why = G.l1_trace_drop(ob.name)
        if why:
            INFO.setdefault("l1_trace_dropped", []).append([ob.name, why])
            delete_object(ob, "L1 trace piece replaced by the r02 L1 rooms: " + why)
            continue
        mb = rebuild_partitions_of(ob, 1, G.FFL[1], G.FFL[1] + 3.02, polys, raw, cuts, st)
        if replace_mesh(ob, mb):
            HANDLED.add(ob.name)
            INFO["replaced"].append(ob.name)
        else:
            delete_object(ob, "L1 trace piece lies wholly in the porch/lobby/elevator/stair or outside the footprint")
    hall = MB("KNOY2_L1_StairB_Hall_Walls")
    add_walls(hall, 1, HALL_WALLS, G.FFL[1], G.FFL[2], mat1, st)
    if hall.faces:
        hob = hall.build(coll, root)
        HANDLED.add(hob.name)
        INFO["created"].append(hob.name)
    build_l1_rooms(coll, root, cuts, mat1, st)
    st["objects"] = len(trace)
    out["L1"] = st
    for k in (2, 3, 4):
        nm = "KNOY_L%d_TypicalPlan_InteriorPartitions" % k
        ob = bpy.data.objects.get(nm)
        if ob is None or ob.type != "MESH":
            INFO["missing"].append(nm)
            continue
        st = _new_stats()
        mat = next((m for m in ob.data.materials if m is not None), MATS["paint"])
        mb = rebuild_partitions_of(ob, k, G.FFL[k], G.FFL[k] + 3.02, inset_polys(k, INSET_PART),
                                   G.region_polys(k), [ELEV_RECT, ELEV_FRONT, HALL_CUT, CORE_CUT] +
                                   ([(-2.95,-20.45,3.60,-14.00)] if k==3 else []), st,
                                   drop=drop_symbols)
        add_walls(mb, k, HALL_WALLS, G.FFL[k], G.FFL[k + 1], mat, st)
        add_walls(mb, k, CORE_WALLS + ([W5] if k < 4 else []), G.FFL[k], G.FFL[k] + 3.02, mat, st)
        if k == 3:
            # Clip all final wall faces crossing the studio, including connectors emitted
            # after the initial rectangular plan cuts. Leave unrelated polygons intact.
            clean = MB(ob.name)
            for face in mb.faces:
                coords = [mb.verts[i] for i in face]
                if (min(p[0] for p in coords) < 3.60 and max(p[0] for p in coords) > -2.95
                    and min(p[1] for p in coords)<-14 and max(p[1] for p in coords)>-20.45):
                    for piece in keep_outside_studio(coords):
                        clean.face(piece, mat)
                else:
                    clean.face(coords,mat)
            mb = clean
            # 346 core from the CERIAS/242 overlay. Keep a north door opening.
            add_walls(mb, k, [((-2.89,-20.38),(3.53,-20.38),.12),
                              ((-2.89,-20.38),(-2.89,-14.06),.12),
                              ((3.53,-20.38),(3.53,-14.06),.12),
                              ((-2.89,-14.06),(.65,-14.06),.12),
                              ((1.75,-14.06),(3.53,-14.06),.12)],
                      G.FFL[k], G.FFL[k]+3.02, mat, st)
            mb.box((.65,-14.12,G.FFL[k]+2.12),(1.75,-14,G.FFL[k]+3.02),mat)
        if replace_mesh(ob, mb):
            HANDLED.add(ob.name)
            INFO["replaced"].append(ob.name)
        else:
            delete_object(ob, "no partition left after clipping")
        out["L%d" % k] = st
    INFO["partition_stats"] = out
    log("partitions:", out)


def ray_poly_entry(o, r, poly):
    """Smallest t >= 0 with o + t*r inside polygon poly (0 if o is inside), or None.
    Same parametrisation as clip_segment."""
    if G.point_in_poly(o, poly):
        return 0.0
    best = None
    n = len(poly)
    for i in range(n):
        c, e = poly[i], poly[(i + 1) % n]
        f = G.sub(e, c)
        den = G.cross(r, f)
        if abs(den) < 1e-12:
            continue
        ca = G.sub(c, o)
        t = G.cross(ca, f) / den
        s = G.cross(ca, r) / den
        if t >= 0.0 and -1e-9 <= s <= 1.0 + 1e-9 and (best is None or t < best):
            best = t
    return best


def glass_clearance(min_clear=1.5, reach=60.0):
    """r02 diagnostic (r01 review: partitions 0.46-1.43 m behind the NW_9_10 and D glass; sight
    lines through the W3 / SB_E L1 glass that leave the building).  For every strip pane on L1-L4
    a 2D ray runs from the pane centre along the inward normal: distance from the face line to the
    first partition (PART_RECTS), or 'open' if the ray leaves the storey footprint first."""
    out = {"min_clear": min_clear, "panes": 0, "close": [], "open": [], "by_face": {}}
    for o in G.openings():
        if o["kind"] != "strip" or o["k"] not in (1, 2, 3, 4):
            continue
        k = o["k"]
        A, d, ni, _ = face_axes(o["face"])
        d0 = T + 0.02 + o.get("inset", 0.0)
        raw = G.region_polys(k)
        rects = PART_RECTS.get(k, [])
        key = "%s_L%d" % (o["face"], k)
        bf = out["by_face"].setdefault(key, {"panes": 0, "close": 0, "open": 0, "min": None})
        for i in range(o["n"]):
            u = o["u0"] + (i + 0.5) * (o["u1"] - o["u0"]) / o["n"]
            p = fpt(A, d, ni, u, d0)
            far = None
            for (a, b) in clip_segment(p, G.add(p, G.mul(ni, reach)), raw):
                if G.length(G.sub(a, p)) < 1e-6:
                    far = G.length(G.sub(b, p))
                    break
            ts = [(t, j) for j, t in enumerate(ray_poly_entry(p, ni, q) for q in rects) if t is not None]
            hit, hj = min(ts) if ts else (None, None)
            out["panes"] += 1
            bf["panes"] += 1
            if hit is None or (far is not None and hit >= far):
                out["open"].append([key, round(u, 2), None if far is None else round(d0 + far, 2)])
                bf["open"] += 1
                continue
            dist = d0 + hit
            if bf["min"] is None or dist < bf["min"]:
                bf["min"] = round(dist, 2)
            if dist < min_clear:
                out["close"].append([key, round(u, 2), round(dist, 2)])
                bf["close"] += 1
                R = rects[hj]  # [p-o, q-o, q+o, p+o]: angle of the hit wall to the face, its axis ends
                e = G.sub(R[1], R[0])
                L = G.length(e)
                ang = math.degrees(math.acos(min(1.0, abs(G.dot(e, d)) / L))) if L > 1e-9 else None
                c0, c1 = G.mul(G.add(R[0], R[3]), 0.5), G.mul(G.add(R[1], R[2]), 0.5)
                out.setdefault("close_detail", []).append(
                    [key, round(u, 2), round(dist, 2), None if ang is None else round(ang, 1),
                     [round(c0[0], 2), round(c0[1], 2)], [round(c1[0], 2), round(c1[1], 2)], round(L, 2)])
    INFO["glass_clearance"] = out
    log("glass clearance: %d panes, %d closer than %.1f m, %d open (no partition before the far wall)"
        % (out["panes"], len(out["close"]), min_clear, len(out["open"])))
    return out


def relevel_doors_fixtures(coll, root, old):
    rx = re.compile(r"^KNOY_L(\d)_(TypicalPlan_Door|PlanFixture)")
    n_ok = 0
    n_fix, clashes = 0, []
    for ob in sorted(list(coll.all_objects), key=lambda o: o.name):
        m = rx.match(ob.name)
        if not m:
            continue
        k = int(m.group(1))
        if k not in G.FFL or k not in old:
            INFO["warnings"].append("no level for %s" % ob.name)
            continue
        c = bbox_centre2(world_bbox(ob))
        if not in_polys(c, inset_polys(k, 0.4)):
            delete_object(ob, "outside the L%d footprint (NE setbacks)" % k)
            continue
        if in_rect(c, ELEV_RECT):
            delete_object(ob, "inside the elevator shaft (estimate)")
            continue
        if m.group(2) == "PlanFixture":
            # r02 (r01 review: WC_A05 clashed with the relocated stair B): no fixture may overlap a
            # stair hall on its level; the overlaps found are logged (empty list = no clash)
            bb = world_bbox(ob)
            fr = (bb[0][0], bb[0][1], bb[1][0], bb[1][1])
            hit = [s["name"] for s in STAIR_RECTS if k in (s["k0"], s["k1"]) and aabb_overlap(fr, s["rect"])]
            n_fix += 1
            if hit:
                clashes.append({"fixture": ob.name, "stairs": hit})
                delete_object(ob, "overlaps stair hall %s on L%d" % (hit[0], k))
                continue
        if m.group(2) == "TypicalPlan_Door":
            if k==3 and in_rect(c,(-2.95,-20.45,3.60,-14.00)):
                delete_object(ob, "studio replaces generic plan")
                continue
            dm = min([seg_dist(c, p, q) - hw for (p, q, hw) in PART_SEGS.get(k, [])] or [99.0])
            if dm > 1.0:
                delete_object(ob, "door with no partition within 1 m after clipping")
                continue
        W = obj_matrix(ob)
        ob.parent = root
        ob.matrix_parent_inverse = I4
        ob.matrix_basis = Matrix.Translation((0.0, 0.0, G.FFL[k] - old[k])) @ W
        HANDLED.add(ob.name)
        n_ok += 1
    INFO["fixture_stair_check"] = {"fixtures_checked": n_fix, "clashes": clashes}
    log("doors/fixtures re-levelled: %d; fixtures checked against stair halls: %d, clashes: %d"
        % (n_ok, n_fix, len(clashes)))


def fix_stair_landings(obs):
    """r02: the first-pass stair meshes put the full-width mid-landing in the middle of the run,
    floating between the two flights (r01 int_stair_B), and the start pad 0.10 m above the floor.
    Move the mid-landing to the end of the first flight (where the second flight starts) and drop
    the pad so its top is flush with the floor. Shared meshes are edited once."""
    done, fixed = set(), []
    for ob in obs:
        me = ob.data
        if me is None or me.name in done:
            continue
        done.add(me.name)
        W = world_co(ob)
        ext = W.max(axis=0) - W.min(axis=0)
        z0w = float(W[:, 2].min())
        ra, ca = (1, 0) if ext[1] >= ext[0] else (0, 1)
        info = [{"idx": g, "lo": W[g].min(axis=0), "hi": W[g].max(axis=0)} for g in mesh_components(me)]

        def zc(b):
            return 0.5 * float(b["lo"][2] + b["hi"][2])
        land = [b for b in info if b["hi"][ca] - b["lo"][ca] > 0.8 * ext[ca]]
        tread = [b for b in info if b["hi"][ca] - b["lo"][ca] <= 0.8 * ext[ca]]
        mids = [b for b in land if z0w + 0.25 * ext[2] < zc(b) < z0w + 0.75 * ext[2]]
        pads = [b for b in land if zc(b) < z0w + 0.1 * ext[2] and b["hi"][2] - z0w > 0.01]
        f1 = sorted([b for b in tread if mids and b["hi"][2] <= mids[0]["hi"][2] + 0.01], key=zc)
        if len(mids) != 1 or len(f1) < 2:
            INFO["warnings"].append("stair %s: landing fix skipped (%d mid landings, %d first-flight "
                                    "treads)" % (ob.name, len(mids), len(f1)))
            continue
        mid, last = mids[0], f1[-1]
        if f1[-1]["lo"][ra] > f1[0]["lo"][ra]:
            d_run = float(last["hi"][ra] + 0.007 - mid["lo"][ra])
        else:
            d_run = float(last["lo"][ra] - 0.007 - mid["hi"][ra])
        moves = [(mid, [d_run if ra == 0 else 0.0, d_run if ra == 1 else 0.0, 0.0])]
        moves += [(p, [0.0, 0.0, z0w - float(p["hi"][2])]) for p in pads]
        Mi = obj_matrix(ob).inverted().to_3x3()
        for b, dw in moves:
            dl = Mi @ Vector(dw)
            for i in b["idx"]:
                me.vertices[i].co += dl
        me.update()
        fixed.append({"mesh": me.name, "mid_landing_shift_m": round(d_run, 3),
                      "pads_lowered": [round(z0w - float(p["hi"][2]), 3) for p in pads]})
    INFO["stair_landing_fix"] = fixed
    log("stair landings:", fixed)


def map_stair_b(ob):
    """r02: move the core-B flights into stair hall 2S02 (B_XF in world space, baked into the mesh so a
    rotated object is not sheared). a*c > 0, so face winding and normals stay valid."""
    a, b, c, d = B_XF
    Mw = obj_matrix(ob)
    Mi = Mw.inverted()
    me = ob.data
    for v in me.vertices:
        p = Mw @ v.co
        v.co = Mi @ Vector((a * p.x + b, c * p.y + d, p.z))
    me.update()
    W = world_co(ob)
    INFO.setdefault("stair_b_map", []).append(
        {"mesh": me.name, "lo": [round(float(x), 3) for x in W.min(axis=0)],
         "hi": [round(float(x), 3) for x in W.max(axis=0)]})


def fix_stair_b(obs):
    """r02: after map_stair_b and fix_stair_landings, delete the first-pass end pads (the slabs at the
    north end of hall 2S02 are the floor landings) and stretch the mid landing to the south wall."""
    done, out = set(), []
    for ob in obs:
        me = ob.data
        if "Core_B" not in ob.name or me is None or me.name in done:
            continue
        done.add(me.name)
        W = world_co(ob)
        ext = W.max(axis=0) - W.min(axis=0)
        z0w = float(W[:, 2].min())
        info = [{"idx": g, "lo": W[g].min(axis=0), "hi": W[g].max(axis=0)} for g in mesh_components(me)]
        land = [b for b in info if b["hi"][0] - b["lo"][0] > 0.8 * ext[0]]

        def in_mid(b):
            return z0w + 0.25 * ext[2] < 0.5 * float(b["lo"][2] + b["hi"][2]) < z0w + 0.75 * ext[2]
        mids = [b for b in land if in_mid(b)]
        pads = [b for b in land if not in_mid(b)]
        if len(mids) != 1 or len(pads) != 2:
            INFO["warnings"].append("stair %s: core-B fix skipped (%d mid landings, %d end pads)"
                                    % (ob.name, len(mids), len(pads)))
            continue
        mid = mids[0]
        lo_y = float(mid["lo"][1])
        y_s = B_HOLE[1] + 0.05
        dl = obj_matrix(ob).inverted().to_3x3() @ Vector((0.0, y_s - lo_y, 0.0))
        n_ext = 0
        for i in mid["idx"]:
            if float(W[i, 1]) < lo_y + 0.01:
                me.vertices[i].co += dl
                n_ext += 1
        dv = [i for p in pads for i in p["idx"]]
        bm = bmesh.new()
        bm.from_mesh(me)
        bm.verts.ensure_lookup_table()
        bmesh.ops.delete(bm, geom=[bm.verts[i] for i in dv], context="VERTS")
        bm.to_mesh(me)
        bm.free()
        me.update()
        out.append({"mesh": me.name, "mid_landing_y": [round(y_s, 3), round(float(mid["hi"][1]), 3)],
                    "mid_verts_moved": n_ext, "pads_deleted_z": [round(float(p["hi"][2]), 3) for p in pads]})
    INFO["stair_b_fix"] = out
    log("stair B:", out)


def relevel_stairs(coll, root, old):
    rx = re.compile(r"^KNOY_Stair_L(\d)_L(\d)_(.+)$")
    names = {o.name for o in coll.all_objects}
    kept = []
    b_done = set()
    for ob in sorted([o for o in coll.all_objects if rx.match(o.name)], key=lambda o: o.name):
        m = rx.match(ob.name)
        k0, k1, tail = int(m.group(1)), int(m.group(2)), m.group(3)
        if k0 not in old or k1 not in old or k1 not in G.FFL:
            INFO["warnings"].append("stair %s: unknown levels" % ob.name)
            continue
        s = (G.FFL[k1] - G.FFL[k0]) / (old[k1] - old[k0])
        A = (Matrix.Translation((0.0, 0.0, G.FFL[k0])) @ Matrix.Diagonal((1.0, 1.0, s, 1.0))
             @ Matrix.Translation((0.0, 0.0, -old[k0])))
        if "Core_C" in tail:
            A = Matrix.Translation((0.0, 1.2, 0.0)) @ A
        W = obj_matrix(ob)
        ob.parent = root
        ob.matrix_parent_inverse = I4
        ob.matrix_basis = A @ W
        if "Core_B" in tail and ob.data is not None and ob.data.name not in b_done:
            b_done.add(ob.data.name)
            map_stair_b(ob)
        bb = world_bbox(ob)
        if not in_polys(bbox_centre2(bb), inset_polys(k1, 0.4)):
            delete_object(ob, "stair flight to L%d outside the L%d footprint" % (k1, k1))
            continue
        HANDLED.add(ob.name)
        STAIR_RECTS.append({"name": ob.name, "k0": k0, "k1": k1,
                            "rect": (bb[0][0], bb[0][1], bb[1][0], bb[1][1]), "z": (bb[0][2], bb[1][2])})
        kept.append(ob)
    fix_stair_landings(kept)
    fix_stair_b(kept)
    for ob in kept:
        m = rx.match(ob.name)
        if (int(m.group(1)), int(m.group(2))) != (2, 3):
            continue
        nn = ob.name.replace("_L2_L3_", "_L1_L2_", 1)
        if nn in names or bpy.data.objects.get(nn) is not None:
            continue
        bb = world_bbox(ob)
        if not in_polys(bbox_centre2(bb), inset_polys(1, 0.4)):
            continue
        dup = ob.copy()
        dup.name = nn
        for c_ in ob.users_collection:
            c_.objects.link(dup)
        dup.parent = root
        dup.matrix_parent_inverse = I4
        dup.matrix_basis = Matrix.Translation((0.0, 0.0, G.FFL[1] - G.FFL[2])) @ ob.matrix_basis
        HANDLED.add(dup.name)
        INFO["created"].append("%s (linked duplicate of %s)" % (dup.name, ob.name))
        STAIR_RECTS.append({"name": dup.name, "k0": 1, "k1": 2,
                            "rect": (bb[0][0], bb[0][1], bb[1][0], bb[1][1]),
                            "z": (bb[0][2] - G.F2F, bb[1][2] - G.F2F)})
    for s in STAIR_RECTS:
        if "Core_B" in s["name"]:
            s["rect"] = B_HOLE             # r02: the slab/ceiling hole is the whole stair hall 2S02
    log("stairs: %d kept, %d stair rectangles" % (len(kept), len(STAIR_RECTS)))


def roof_bottom(name):
    for nm, k, names, key in G.ROOFS:
        if nm == name:
            top = G.ROOF_Z[key]
            return top - 0.45 if k == 5 else min(top - 0.3, G.FFL[k + 1] - 0.3)
    return None


def dist_to_ring(p):
    n = len(G.RING)
    return min(seg_dist(p, G.RING[i], G.RING[(i + 1) % n]) for i in range(n))


def rebuild_columns():
    nm = "KNOY_Structural_Columns_And_Core"
    ob = bpy.data.objects.get(nm)
    if ob is None or ob.type != "MESH":
        INFO["missing"].append(nm)
        return
    if ob.data.users > 1:
        ob.data = ob.data.copy()
    me = ob.data
    W = world_co(ob)
    comps = mesh_components(me)
    newco, drop, kept = {}, [], 0
    for comp in comps:
        P_ = W[comp]
        c = (float(P_[:, 0].mean()), float(P_[:, 1].mean()))
        bbx = (float(P_[:, 0].min()), float(P_[:, 1].min()), float(P_[:, 0].max()), float(P_[:, 1].max()))
        r = G.roof_at(c)
        reason = None
        if r is None or not G.point_in_poly(c, G.RING):
            reason = "outside the footprint"
        elif min(dist_to_ring((float(x), float(y))) for x, y in P_[:, :2]) < 0.6:
            reason = "within 0.6 m of the facade (would show in the glazing)"
        elif aabb_overlap(bbx, LOBBY_RECT) or aabb_overlap(bbx, ELEV_RECT):
            reason = "overlaps the porch/lobby or the elevator shaft"
        if reason:
            drop.extend(comp)
            INFO["dropped"].append({"object": nm, "centre": [round(c[0], 2), round(c[1], 2)], "reason": reason})
            continue
        zmn, zmx = float(P_[:, 2].min()), float(P_[:, 2].max())
        # clip to the LOWEST roof over the component's plan, so that a core spanning a terrace
        # riser never rises through the lower roof (r01a white box above the entrance block)
        bots = []
        for x, y in P_[:, :2]:
            rr = G.roof_at((c[0] + 0.98 * (float(x) - c[0]), c[1] + 0.98 * (float(y) - c[1])))
            if rr is not None:
                bots.append(roof_bottom(rr[0]))
        ztop = (min(bots) if bots else roof_bottom(r[0])) + 0.10
        for i in comp:
            t = (float(W[i, 2]) - zmn) / (zmx - zmn) if zmx - zmn > 1e-6 else 0.0
            newco[i] = (float(W[i, 0]), float(W[i, 1]), 0.15 + t * (ztop - 0.15))
        COL_RECTS.append((float(P_[:, 0].min()), float(P_[:, 1].min()),
                          float(P_[:, 0].max()), float(P_[:, 1].max())))
        kept += 1
    bm = bmesh.new()
    bm.from_mesh(me)
    bm.verts.ensure_lookup_table()
    for i, co in newco.items():
        bm.verts[i].co = co
    dv = [bm.verts[i] for i in drop]
    if dv:
        bmesh.ops.delete(bm, geom=dv, context="VERTS")
    bm.to_mesh(me)
    bm.free()
    me.update()
    ob.parent = ROOT_OB
    ob.matrix_parent_inverse = I4
    ob.matrix_basis = I4
    HANDLED.add(nm)
    log("columns: %d kept, %d dropped (of %d)" % (kept, len(comps) - kept, len(comps)))


# ------------------------------------------------------ second-pass interior
def merge_rects(rects):
    rs = [list(r) for r in rects]
    changed = True
    while changed:
        changed = False
        for i in range(len(rs)):
            for j in range(i + 1, len(rs)):
                a, b = rs[i], rs[j]
                if a[0] <= b[2] and b[0] <= a[2] and a[1] <= b[3] and b[1] <= a[3]:
                    rs[i] = [min(a[0], b[0]), min(a[1], b[1]), max(a[2], b[2]), max(a[3], b[3])]
                    del rs[j]
                    changed = True
                    break
            if changed:
                break
    return [tuple(r) for r in rs]


def holes_in(poly, rects, margin=0.05):
    out = []
    for r in merge_rects(rects):
        rr = shrink_rect(r, margin)
        if rr is None or rr[2] - rr[0] < 0.3 or rr[3] - rr[1] < 0.3:
            continue
        if all(G.point_in_poly(p, poly) for p in rect4(rr)) and not any(in_rect(v, rr) for v in poly):
            out.append(rr)
    return out


def hole_pts(h):
    """Hole outline: an axis-aligned rect (x0, y0, x1, y1) or a polygon (list of 2D points)."""
    return [tuple(p) for p in h] if isinstance(h[0], (tuple, list)) else rect4(h)


def hole_info(h):
    if isinstance(h[0], (tuple, list)):
        return [[round(p[0], 2), round(p[1], 2)] for p in h]
    return [round(v, 2) for v in h]


def poly_holes_in(poly, holes):
    """r02: polygon holes inside poly with no poly vertex inside them, wound counter-clockwise
    like rect4 holes."""
    out = []
    for h in holes:
        h = [tuple(p) for p in h]
        if all(G.point_in_poly(p, poly) for p in h) and not any(G.point_in_poly(v, h) for v in poly):
            out.append(h if G.signed_area(h) > 0 else h[::-1])
    return out


def _tess(outer, holes, z):
    loops = [[Vector((p[0], p[1], z)) for p in outer]]
    loops += [[Vector((p[0], p[1], z)) for p in hole_pts(h)] for h in holes]
    flat = [v for lp in loops for v in lp]
    tris = tessellate_polygon(loops)
    return flat, tris, len(tris) == len(outer) - 2 + sum(len(hole_pts(h)) + 2 for h in holes)


def cap(mb, outer, holes, z, mat, up):
    nrm = (0, 0, 1 if up else -1)
    if holes:
        flat, tris, ok = _tess(outer, holes, z)
        if ok:
            for tri in tris:
                mb.face([tuple(flat[i]) for i in tri], mat, normal=nrm)
            return True
        INFO["warnings"].append("tessellation failed for a %d-gon with %d holes; holes skipped"
                                % (len(outer), len(holes)))
    mb.face([(p[0], p[1], z) for p in outer], mat, normal=nrm)
    return False


def slab_prism(mb, outer, holes, z0, z1, mat_side, mat_top, mat_bot):
    if holes and not _tess(outer, holes, z1)[2]:
        INFO["warnings"].append("slab holes dropped (tessellation check failed)")
        holes = []
    mb.prism(outer, z0, z1, mat_side, top=False, bottom=False)
    cap(mb, outer, holes, z1, mat_top, True)
    cap(mb, outer, holes, z0, mat_bot, False)
    for h in holes:
        r = hole_pts(h)
        c = (sum(p[0] for p in r) / len(r), sum(p[1] for p in r) / len(r))
        for i in range(len(r)):
            a, b = r[i], r[(i + 1) % len(r)]
            n = (c[0] - (a[0] + b[0]) / 2, c[1] - (a[1] + b[1]) / 2, 0.0)
            mb.face([(a[0], a[1], z0), (b[0], b[1], z0), (b[0], b[1], z1), (a[0], a[1], z1)], mat_side, normal=n)


def build_slabs(coll, root):
    M = MATS
    names = {1: "KNOY_FloorSlab_L1_Ground", 2: "KNOY_FloorSlab_L2", 3: "KNOY_FloorSlab_L3",
             4: "KNOY_FloorSlab_L4", 5: "KNOY_FloorSlab_L5_Penthouse_Tower"}
    obs = []
    for k in (1, 2, 3, 4, 5):
        mb = MB(names[k])
        rects = [s["rect"] for s in STAIR_RECTS if s["k1"] == k] if STAIR_HOLES else []
        if 2 <= k <= 4:
            rects = rects + [ELEV_HOLE]              # r02: open lift hoistway
        for poly in inset_polys(k, 0.2):
            holes = holes_in(poly, rects) + (poly_holes_in(poly, [TOWER_HOIST]) if k >= 2 else [])
            INFO["holes"].append({"slab": names[k], "holes": [hole_info(h) for h in holes]})
            slab_prism(mb, poly, holes, G.FFL[k] - 0.30, G.FFL[k], M["concrete"],
                       M["vct"] if k < 5 else M["concrete"], M["concrete"])
        obs.append(mb.build(coll, root))
    return obs


def build_ceilings(coll, root):
    M = MATS
    obs = []
    tw, td = 1.2192, 0.6096                       # 2 x 4 ft ceiling module
    for k in (1, 2, 3, 4):
        z = G.FFL[k] + G.CEIL_H
        mb = MB("KNOY2_Ceiling_L%d" % k)
        rects = [s["rect"] for s in STAIR_RECTS if s["k0"] == k] if STAIR_HOLES else []
        for poly in inset_polys(k, 0.40):
            holes = holes_in(poly, rects)
            # r02: open hoistways of lifts 2E01 and 2E02 (not lined)
            eh = holes_in(poly, [ELEV_HOLE]) + poly_holes_in(poly, [TOWER_HOIST])
            INFO["holes"].append({"ceiling": "L%d" % k, "holes": [hole_info(h) for h in holes + eh]})
            if cap(mb, poly, holes + eh, z, M["ceiling"], False):
                # r02: line each stair hole from the ceiling up to the slab soffit above, so the
                # unlit plenum no longer shows as a black band over the stairs (r01 int_stair_B)
                zt = G.FFL[k + 1] - 0.30
                for h in holes:
                    c = ((h[0] + h[2]) / 2, (h[1] + h[3]) / 2)
                    r = rect4(h)
                    for i in range(4):
                        a, b = r[i], r[(i + 1) % 4]
                        n = (c[0] - (a[0] + b[0]) / 2, c[1] - (a[1] + b[1]) / 2, 0.0)
                        mb.face([(a[0], a[1], z), (b[0], b[1], z), (b[0], b[1], zt), (a[0], a[1], zt)],
                                M["paint"], normal=n)
        obs.append(mb.build(coll, root))
        tr = MB("KNOY2_Ceiling_Troffers_L%d" % k)
        polys = inset_polys(k, 1.2)
        skip = [grow_rect(s["rect"], 0.3) for s in STAIR_RECTS if k in (s["k0"], s["k1"])]
        skip.append(grow_rect(ELEV_RECT, 0.3))
        if k == 1:
            skip.append(PORCH_RECT)
        parts = [(poly_aabb(r), r) for r in PART_RECTS.get(k, [])] + [(poly_aabb(TOWER_LOBE), TOWER_LOBE)]
        R = 2.7                                       # min centre spacing for gap-filler fixtures
        cells = {}

        def ok(x, y, hx, hy):
            q = (x - hx, y - hy, x + hx, y + hy)
            if not all(in_polys(p, polys) for p in rect4(q)):
                return False
            if any(aabb_overlap(q, s) for s in skip):
                return False
            qa = grow_rect(q, 0.05)
            return not any(aabb_overlap(qa, bb) and convex_overlap(rect4(qa), r) for bb, r in parts)

        def near(x, y):
            gx, gy = int(math.floor(x / R)), int(math.floor(y / R))
            for ix in (gx - 1, gx, gx + 1):
                for iy in (gy - 1, gy, gy + 1):
                    for (px, py) in cells.get((ix, iy), ()):
                        if abs(px - x) < R and abs(py - y) < R:
                            return True
            return False

        def place(x, y, hx, hy):
            q = (x - hx, y - hy, x + hx, y + hy)
            tr.face([(c[0], c[1], z - 0.01) for c in rect4(q)], M["troffer"], normal=(0, 0, -1))
            cells.setdefault((int(math.floor(x / R)), int(math.floor(y / R))), []).append((x, y))
        n = 0
        for i in range(-10, 10):
            x = tw / 2 + 2 * tw * i
            for j in range(-16, 16):
                y = td / 2 + 5 * td * j
                if ok(x, y, 0.60, 0.295):
                    place(x, y, 0.60, 0.295)
                    n += 1
        # gap filler: corridors and narrow rooms the 2.44 x 3.05 m grid misses (centred in the gap)
        nf = 0
        boxes = [poly_aabb(p) for p in polys]
        for i in range(-48, 49):
            x = 0.6 * i
            for j in range(-88, 89):
                y = 0.6 * j
                if near(x, y) or not any(b[0] <= x <= b[2] and b[1] <= y <= b[3] for b in boxes):
                    continue
                for (hx, hy) in ((0.295, 0.60), (0.60, 0.295)):
                    if not ok(x, y, hx, hy):
                        continue
                    xs, ys = [x, x], [y, y]
                    while ok(xs[0] - 0.1, y, hx, hy) and x - xs[0] < 1.0:
                        xs[0] -= 0.1
                    while ok(xs[1] + 0.1, y, hx, hy) and xs[1] - x < 1.0:
                        xs[1] += 0.1
                    xc = 0.5 * (xs[0] + xs[1])
                    while ok(xc, ys[0] - 0.1, hx, hy) and y - ys[0] < 1.0:
                        ys[0] -= 0.1
                    while ok(xc, ys[1] + 0.1, hx, hy) and ys[1] - y < 1.0:
                        ys[1] += 0.1
                    yc = 0.5 * (ys[0] + ys[1])
                    if not (ok(xc, yc, hx, hy) and not near(xc, yc)):
                        xc, yc = x, y
                    place(xc, yc, hx, hy)
                    n += 1
                    nf += 1
                    break
        if n:
            obs.append(tr.build(coll, root))
        INFO.setdefault("troffers", {})["L%d" % k] = {"total": n, "gap_filler": nf}
        log("ceiling L%d: %d troffers (%d gap-filler)" % (k, n, nf))
    return obs


def build_elevator(coll, root):
    M = MATS
    mb = MB("KNOY2_Elevator_Shaft_CMU")
    dr = MB("KNOY2_Elevator_Doors")
    # r02: lift 2E01 (p24): open CMU hoistway from the L1 floor to the L5 slab soffit (the slabs and
    # ceilings have holes inside it), door on the west face at every level
    x0, y0, x1, y1 = ELEV_RECT
    t = 0.2
    zb, zw = G.FFL[1], G.FFL[5] - 0.30
    yc, hw, dh = ELEV_DOOR_YC, ELEV_DOOR_HW, 2.13
    mb.box((x1 - t, y0, zb), (x1, y1, zw), M["cmu"])
    mb.box((x0 + t, y0, zb), (x1 - t, y0 + t, zw), M["cmu"])
    mb.box((x0 + t, y1 - t, zb), (x1 - t, y1, zw), M["cmu"])
    mb.box((x0, y0, zb), (x0 + t, yc - hw, zw), M["cmu"])
    mb.box((x0, yc + hw, zb), (x0 + t, y1, zw), M["cmu"])
    levels = [1, 2, 3, 4]
    for i, k in enumerate(levels):
        f = G.FFL[k]
        top = f + dh
        nxt = G.FFL[levels[i + 1]] if i + 1 < len(levels) else zw
        mb.box((x0, yc - hw, top), (x0 + t, yc + hw, nxt), M["cmu"])
        dr.box((x0 + 0.05, yc - hw, f), (x0 + 0.08, yc - 0.005, top), M["alu"])
        dr.box((x0 + 0.05, yc + 0.005, f), (x0 + 0.08, yc + hw, top), M["alu"])
        dr.box((x0 - 0.02, yc - hw - 0.08, f), (x0 + 0.005, yc - hw, top + 0.08), M["alu"])
        dr.box((x0 - 0.02, yc + hw, f), (x0 + 0.005, yc + hw + 0.08, top + 0.08), M["alu"])
        dr.box((x0 - 0.02, yc - hw, top), (x0 + 0.005, yc + hw, top + 0.08), M["alu"])
    INFO["elevator"] = {"rect": list(ELEV_RECT), "door_y": [yc - hw, yc + hw], "z": [zb, zw],
                        "hole": list(ELEV_HOLE)}
    return [mb.build(coll, root), dr.build(coll, root), build_freight_hoistway(coll, root)]


def build_freight_hoistway(coll, root):
    """r02: freight lift 2E02 in the NW tower lobe (interior_layout.md lines 66 / 83): CMU wall on the
    lobe's internal SE side from the L1 floor into the tower roof slab, with a closed bronze
    hollow-metal door at L1-L4 (u HOIST_DOOR_U from v10; position and the 2.40 m door height are
    estimates).  The three outer brick walls of the lobe close the other sides; slabs L2-L5 and
    ceilings L1-L4 have TOWER_HOIST holes."""
    M = MATS
    fw = MB("KNOY2_Freight_Hoistway_2E02")
    A, B = TOWER_LOBE[0], TOWER_LOBE[3]
    d = G.unit(G.sub(B, A))
    L = G.length(G.sub(B, A))
    c = (sum(p[0] for p in TOWER_LOBE) / 4.0, sum(p[1] for p in TOWER_LOBE) / 4.0)
    nl = G.n_in(d)
    if G.dot(nl, G.sub(c, A)) < 0:
        nl = G.mul(nl, -1.0)                       # depth runs into the lobe
    du0, du1 = HOIST_DOOR_U
    zb, zt = G.FFL[1], G.ROOF_Z[5] - 0.40
    t, dh = 0.20, 2.40
    slab2d(fw, A, d, nl, 0.30, du0, 0.0, t, zb, zt, M["cmu"])
    slab2d(fw, A, d, nl, du1, L - 0.30, 0.0, t, zb, zt, M["cmu"])
    for k in (1, 2, 3, 4):
        f = G.FFL[k]
        top = f + dh
        slab2d(fw, A, d, nl, du0, du1, 0.0, t, top, G.FFL[k + 1] - 0.30 if k < 4 else zt, M["cmu"])
        slab2d(fw, A, d, nl, du0 + 0.005, du1 - 0.005, 0.06, 0.10, f, top, M["door_metal"])
        slab2d(fw, A, d, nl, du0 + 0.005, du1 - 0.005, 0.05, 0.06, f + 1.18, f + 1.22, M["alu"])
        slab2d(fw, A, d, nl, du0 - 0.08, du0, -0.02, 0.005, f, top + 0.08, M["alu"])
        slab2d(fw, A, d, nl, du1, du1 + 0.08, -0.02, 0.005, f, top + 0.08, M["alu"])
        slab2d(fw, A, d, nl, du0, du1, -0.02, 0.005, top, top + 0.08, M["alu"])
    INFO["freight_hoistway"] = {"hole": hole_info(TOWER_HOIST), "door_u": [du0, du1], "z": [zb, zt],
                                "wall": [list(A), list(B)]}
    return fw.build(coll, root)


def build_lobby(coll, root):
    """Entrance lobby behind the vestibule (finishes after psd 4198; layout estimated)."""
    M = MATS
    if "rail_blue" not in M:
        M["rail_blue"] = principled("KNOY2_Rail_Blue", (0.03, 0.12, 0.45), 0.4, 0.3)
    A, d, ni, no = face_axes("ENT")
    pu0, pu1 = G.porch_u()              # r02: lobby as wide as the porch (r01: 5.716..L-0.40)
    po0, po1 = pu0, pu1
    f1 = G.FFL[1]
    zc = f1 + G.CEIL_H

    def q2(u, dep):
        return fpt(A, d, ni, u, dep)

    def q3(u, dep, z):
        p = fpt(A, d, ni, u, dep)
        return (p[0], p[1], z)
    fl = MB("KNOY2_Lobby_Terrazzo_Floor")
    for (ua, ub, da) in ((pu0, po0 - 0.3, 0.45), (po0 - 0.3, po1 + 0.3, 2.8), (po1 + 0.3, pu1, 0.45)):
        if ub - ua > 0.05:
            fl.face([q3(ua, da, f1 + 0.006), q3(ub, da, f1 + 0.006), q3(ub, 9.0, f1 + 0.006),
                     q3(ua, 9.0, f1 + 0.006)], M["terrazzo"], normal=(0, 0, 1))
    wb = MB("KNOY2_Lobby_Brick_Walls_And_Piers")
    # side walls continue the porch returns (depth 0.4-2.8, build_entrance) to depth 9.0
    slab2d(wb, A, d, ni, pu0 - 0.3, pu0, 2.8, 9.0, f1, zc, M["brick"])
    slab2d(wb, A, d, ni, pu1, pu1 + 0.3, 2.8, 9.0, f1, zc, M["brick"])
    # r02 estimate: wall behind the storefront's south end closes the void behind the
    # diagonal porch wall (u x_i..L, depth < 2.8)
    _, x_i, _, _, _ = porch_diag()
    slab2d(wb, A, d, ni, u_of("ENT", x_i), pu1 + 0.3, 2.84, 3.04, f1, zc, M["brick"])
    for u in (6.4, 10.7):
        slab2d(wb, A, d, ni, u - 0.3, u + 0.3, 6.1, 6.7, f1, zc, M["brick"])
    slab2d(wb, A, d, ni, pu1 - 0.9, pu1, 3.0, 6.6, zc - 0.45, zc, M["paint"])      # bulkhead
    lk = MB("KNOY2_Lobby_Lockers_Blue")
    slab2d(lk, A, d, ni, pu1 - 0.45, pu1, 3.0, 6.6, f1, f1 + 1.83, M["locker"])
    k = 0
    dep = 3.0
    while dep < 6.6 - 1e-6:
        slab2d(lk, A, d, ni, pu1 - 0.455, pu1 - 0.445, dep - 0.006, dep + 0.006, f1 + 0.1, f1 + 1.83,
               M["rail"])
        dep += 0.3
        k += 1
    slab2d(lk, A, d, ni, pu1 - 0.455, pu1 - 0.445, 3.0, 6.6, f1 + 0.95, f1 + 0.97, M["rail"])
    rl = MB("KNOY2_Lobby_Rail_Blue")
    runs = [((9.8, 7.0), (9.8, 8.8)), ((9.8, 8.8), (13.0, 8.8)), ((11.0, 7.0), (13.0, 7.0))]
    for (ua, da), (ub, db) in runs:
        for zz in (f1 + 0.5, f1 + 0.96):
            bar3(rl, q3(ua, da, zz), q3(ub, db, zz), 0.045, 0.045, M["rail_blue"])
        Lr = math.hypot(ub - ua, db - da)
        npost = max(1, int(math.ceil(Lr / 1.2)))
        for i in range(npost + 1):
            t = i / npost
            c = q2(ua + (ub - ua) * t, da + (db - da) * t)
            post(rl, c[0], c[1], f1, f1 + 1.005, 0.045, M["rail_blue"])
    fu = MB("KNOY2_Lobby_Furniture")
    for (u, dp) in ((10.8, 7.9), (12.15, 7.9)):
        c = q2(u, dp)
        fu.cylinder(c, 0.45, f1 + 0.72, f1 + 0.75, M["wood"], seg=20)
        fu.cylinder(c, 0.05, f1 + 0.02, f1 + 0.72, M["rail"], seg=8)
        fu.cylinder(c, 0.25, f1, f1 + 0.02, M["rail"], seg=12)
        for ang in (90.0, 210.0, 330.0):
            a_ = math.radians(ang)
            cx, cy = c[0] + 0.66 * math.cos(a_), c[1] + 0.66 * math.sin(a_)
            fu.box((cx - 0.2, cy - 0.2, f1 + 0.43), (cx + 0.2, cy + 0.2, f1 + 0.47), M["wood"])
            for (sx, sy) in ((-0.17, -0.17), (0.17, -0.17), (0.17, 0.17), (-0.17, 0.17)):
                fu.box((cx + sx - 0.02, cy + sy - 0.02, f1), (cx + sx + 0.02, cy + sy + 0.02, f1 + 0.43),
                       M["wood"])
            bx, by = cx + 0.19 * math.cos(a_), cy + 0.19 * math.sin(a_)
            px, py = -math.sin(a_) * 0.19, math.cos(a_) * 0.19
            fu.oriented_box((bx - px, by - py), (bx + px, by + py), 0.015, f1 + 0.47, f1 + 0.88, M["wood"])
    slab2d(fu, A, d, ni, pu0 + 0.03, pu0 + 0.45, 7.0, 8.8, f1 + 0.42, f1 + 0.46, M["wood"])  # bench
    for dp in (7.1, 8.7):
        slab2d(fu, A, d, ni, pu0 + 0.06, pu0 + 0.42, dp - 0.03, dp + 0.03, f1, f1 + 0.42, M["rail"])
    return [fl.build(coll, root), wb.build(coll, root), lk.build(coll, root), rl.build(coll, root),
            fu.build(coll, root)]


def build_specialties(coll, root):
    """Photo-based fitout estimates. Coordinates follow interior_layout.md, 106/114/346."""
    M = MATS
    out = []
    blue, silver, dark = M['rail_blue'], M['rtu'], M['rail']
    maple = principled("KNOY3_ButcherBlock", (.65, .41, .18), .43)
    green = principled("KNOY3_StudioGreen", (.04, .45, .07), .85)
    def lamp(x, y, z, watts, width):
        data = bpy.data.lights.new("KNOY3_InteriorPanel", "AREA")
        data.energy, data.size, data.color = watts, width, (1, .955, .89)
        ob = bpy.data.objects.new(data.name, data)
        coll.objects.link(ob)
        ob.parent, ob.location = root, (x, y, z)
        out.append(ob)
    f = G.FFL[1]
    for x, y in [(-7,-36),(-6,-29),(1,-36),(1,-29),(2,-23),(2,-18),
                 (-11.1,-37),(-11.1,-31),(-11.1,-25),(3,-9),(2,-13)]:
        lamp(x,y,f+G.CEIL_H-.06, 95, 1.6)
    mb = MB("KNOY3_106_Mechanics")
    z = f+.94
    for x,y in INFO["lab_benches"]["L1"]["xy"]:
        if x>0 and y>-32.4:
            continue
        mb.box((x-1.53,y-.41,z-.04),(x+1.53,y+.41,z),maple)
        for u in (-1.1,-.36,.36,1.1):
            for h in (.14,.36,.58):
                mb.box((x+u-.35,y+.376,f+h),(x+u+.35,y+.395,f+h+.20), silver)
                mb.box((x+u-.10,y+.396,f+h+.15),(x+u+.10,y+.42,f+h+.17), dark)
        if x>0:
            continue
        for a in (x-.78, x+.78):
            mb.box((a-.31,y-.24,z),(a+.31,y+.24,z+.12),blue)
            for u in (a-.22,a+.22):
                mb.cylinder((u,y),.035,z+.12,z+.93,M["alu"],seg=12)
            for h in (.48,.9):
                mb.box((a-.29,y-.09,z+h),(a+.29,y+.09,z+h+.105),blue)
            mb.cylinder((a,y),.07,z+.12,z+.21,dark,seg=14)
            mb.cylinder((a,y),.07,z+.38,z+.48,dark,seg=14)
            mb.cylinder((a,y),.02,z+.21,z+.38,silver,seg=10)
            mb.box((a+.31,y-.16,z),(a+.52,y+.15,z+.32),silver)
            mb.box((a+.34,y+.151,z+.16),(a+.49,y+.16,z+.28),dark)
    out.append(mb.build(coll,root))
    mb = MB("KNOY3_114_TrainerBays")
    for x in (-1.2,4.9):
        for y in (-26.2,-23.3,-20.4):
            for u in (x-.84,x+.84):
                post(mb,u,y,f,f+2,.065,silver)
                mb.box((u-.06,y-.42,f),(u+.06,y+.42,f+.09),dark)
            mb.box((x-.87,y-.4,f+.78),(x+.87,y+.4,f+.85),silver)
            mb.box((x-.82,y-.36,f+.851),(x+.82,y+.36,f+.86),dark)
            for i in range(12):
                h=f+.9+i*.094
                mb.box((x-.83,y-.04,h),(x+.83,y+.04,h+.084),M["white_unit"])
            for i in range(4):
                a=x-.62+i*.38
                h=f+1.68-(i%2)*.2
                mb.box((a-.11,y+.04,h-.10),(a+.11,y+.17,h+.1),silver)
                mb.box((a-.06,y+.171,h-.05),(a+.06,y+.18,h+.06),dark)
                path=[(a+.08*(1-math.cos(t*.314)),y+.19+.14*math.sin(t*.314),
                       h-.04-.48*math.sin(t*.314)) for t in range(11)]
                for p,q in zip(path,path[1:]):
                    bar3(mb,p,q,.023,.023,blue)
    out.append(mb.build(coll,root))
    mb = MB("KNOY3_346_Cyclorama")
    f = G.FFL[3]
    mb.box((-2.6,-19.85,f+.006),(3.1,-14.9,f+.022),green)
    mb.box((-2.61,-19.88,f),(3.1,-19.85,f+2.88),green)
    mb.box((-2.64,-19.85,f),(-2.6,-14.9,f+2.88),green)
    for i in range(12):
        a,b = [math.pi*j/24 for j in (i,i+1)]
        def c(t):
            return -19.35-.5*math.sin(t), f+.522-.5*math.cos(t)
        mb.face([(-2.6,*c(a)),(3.1,*c(a)),(3.1,*c(b)),(-2.6,*c(b))],green,normal=(0,1,1))
    mb.box((-2.65,-19.9,f+2.9),(3.15,-14.9,f+2.94),dark)
    for x in (-2,-1,0,1,2):
        for y in (-19,-18,-17,-16):
            mb.cylinder((x,y),.055,f+2.89,f+2.9,M["white_unit"],seg=10)
    for x in (-1.6,.25,2):
        post(mb,x,-18,f+2.67,f+2.9,.035,dark)
        mb.cylinder((x,-18),.15,f+2.46,f+2.71,dark,seg=16)
        mb.cylinder((x,-18),.13,f+2.45,f+2.46,M['troffer'],seg=16)
        lamp(x,-18,f+2.44,24,.6)
    out.append(mb.build(coll,root))
    mb = MB("KNOY4_346_MonitorCart")
    for x in (1.83,2.57):
        for y in (-18.65,-18.17):
            mb.cylinder((x,y),.055,f+.022,f+.12,dark,seg=10)
            post(mb,x,y,f+.12,f+.96,.035,silver)
    for h in (.12,.51,.95):
        mb.box((1.78,-18.7,f+h),(2.62,-18.12,f+h+.04),dark)
    mb.box((2.03,-18.54,f+.99),(2.37,-18.26,f+1.035),silver)
    post(mb,2.2,-18.4,f+1.035,f+1.3,.07,dark)
    mb.box((1.8,-18.46,f+1.18),(2.6,-18.37,f+1.67),dark)
    mb.box((1.83,-18.37,f+1.21),(2.57,-18.36,f+1.64),M['pv'])
    out.append(mb.build(coll,root))
    mb = MB("KNOY3_StairB_Carriages")
    for s in STAIR_RECTS:
        if 'Core_B' not in s['name']:
            continue
        ob = bpy.data.objects[s['name']]
        w = world_co(ob)
        flights = {False:[],True:[]}
        for g in mesh_components(ob.data):
            a,b = w[g].min(axis=0), w[g].max(axis=0)
            if b[0]-a[0] > 3:
                continue
            flights[(a[0]+b[0])*.5 < -14.455].append((a,b))
        for seq in flights.values():
            seq.sort(key=lambda p:p[1][2])
            assert len(seq)>3
            dy=seq[1][0][1]-seq[0][0][1]
            rise=seq[1][1][2]-seq[0][1][2]
            for a,b in seq:
                mb.box((a[0]+.006,a[1]+.004,b[2]-rise-.02),(b[0]-.006,b[1]-.004,a[2]+.001),M['concrete'])
            for x in (seq[0][0][0]+.09,seq[0][1][0]-.09):
                points=[]
                for i,(a,b) in enumerate(seq):
                    y=(a[1]+b[1])*.5
                    points.append((x,y,b[2]))
                    post(mb,x,y,b[2],b[2]+.93,.033,dark)
                p,q=points[0],points[-1]
                for h,width,depth,mat in [(-.36,.13,.245,M['concrete']),(.47,.025,.03,dark),(.92,.055,.055,blue)]:
                    bar3(mb,(x,p[1]-dy*.5,p[2]+h-rise*.5),(x,q[1]+dy*.5,q[2]+h+rise*.5),width,depth,mat)
        lamp(-14.45,-1.35,s['z'][1]+.44,62,1.5)
    out.append(mb.build(coll,root))
    return out


def build_lab_benches(coll, root):
    """Teaching-lab benches (linked duplicates) in the central labs, every level."""
    M = MATS
    mb = MB("KNOY2_LabBench_Unit")
    mb.box((-1.5, -0.375, 0.0), (1.5, 0.375, 0.86), M["cabinet"])
    mb.box((-1.52, -0.40, 0.86), (1.52, 0.40, 0.90), M["bench_top"])
    for sx in (-0.75, 0.75):
        mb.cylinder((sx, -0.75), 0.20, 0.0, 0.02, M["chair"], seg=10)
        mb.cylinder((sx, -0.75), 0.03, 0.02, 0.60, M["alu"], seg=6)
        mb.cylinder((sx, -0.75), 0.18, 0.60, 0.65, M["chair"], seg=12)
    me = mb_to_mesh(mb, "KNOY2_LabBench_Unit")
    obs = []
    stats = {}
    for k in (1, 2, 3, 4):
        polys = inset_polys(k, 0.5)
        obst = [(poly_aabb(r), r) for r in PART_RECTS.get(k, [])]
        obst += [(r, rect4(r)) for r in COL_RECTS]
        obst += [(s["rect"], rect4(s["rect"])) for s in STAIR_RECTS if k in (s["k0"], s["k1"])]
        obst.append((ELEV_RECT, rect4(ELEV_RECT)))
        n = skipped = 0
        xy = []
        for x in (-7.2, -3.2, 0.8, 4.8, 8.8):
            for y in (-39.7, -37.1, -34.5, -31.9, -29.3):
                fpr = (x - 1.6, y - 1.0, x + 1.6, y + 0.45)
                if not all(in_polys(p, polys) for p in rect4(fpr)):
                    skipped += 1
                    continue
                g = grow_rect(fpr, 0.15)
                if any(aabb_overlap(g, bb) and convex_overlap(rect4(g), r) for bb, r in obst):
                    skipped += 1
                    continue
                n += 1
                ob = bpy.data.objects.new("KNOY2_LabBench_L%d_%02d" % (k, n), me)
                coll.objects.link(ob)
                ob.parent = root
                ob.location = (x, y, G.FFL[k])
                obs.append(ob)
                xy.append([x, y])
        stats["L%d" % k] = {"placed": n, "skipped": skipped, "xy": xy}
    INFO["lab_benches"] = stats
    log("lab benches:", stats)
    return obs


def build_penthouse(coll, root):
    M = MATS
    mb = MB("KNOY2_Penthouse_AirHandlers")
    z = G.FFL[5]
    for (x0, x1, y0, y1, h) in ((-15.5, -10.5, -2.5, 0.0, 2.4), (-15.5, -10.5, 1.0, 3.6, 2.4),
                                (-9.5, -5.0, -3.0, -0.8, 2.2)):
        mb.box((x0, y0, z), (x1, y1, z + h), M["ahu"])
        mb.box((x0 + 0.8, y0 + 0.5, z + h), (x0 + 1.6, y1 - 0.5, z + h + 0.8), M["ahu"])
    return [mb.build(coll, root)]


# ------------------------------------------------------------- portability
def clean_portability():
    packed, removed = [], []
    for im in list(bpy.data.images):
        if im.type in ("RENDER_RESULT", "COMPOSITING"):
            continue
        if im.source not in ("FILE", "SEQUENCE", "MOVIE") or im.packed_file is not None:
            continue
        fp = im.filepath or ""
        ok = False
        if fp and not URL_RX.search(fp):
            try:
                if os.path.exists(bpy.path.abspath(fp)):
                    im.pack()
                    ok = True
                    packed.append(im.name)
            except Exception:  # noqa: BLE001
                ok = False
        if not ok:
            for idb in list(bpy.data.materials) + list(bpy.data.worlds):
                if idb.node_tree:
                    for n in idb.node_tree.nodes:
                        if getattr(n, "image", None) == im:
                            n.image = None
            removed.append("%s (%s)" % (im.name, fp))
            bpy.data.images.remove(im)
    libs = [lb.filepath for lb in bpy.data.libraries]
    for lb in list(bpy.data.libraries):
        try:
            bpy.data.libraries.remove(lb)
        except Exception as ex:  # noqa: BLE001
            INFO["warnings"].append("library %s: %s" % (lb.filepath, ex))
    urls = []
    for ob in bpy.data.objects:
        for key in ob.keys():
            try:
                v = ob[key]
            except Exception:  # noqa: BLE001
                continue
            if isinstance(v, str) and URL_RX.search(v):
                urls.append("%s[%s]" % (ob.name, key))
    INFO["portability"] = {"packed": packed, "removed_images": removed, "removed_libraries": libs,
                           "url_custom_props": urls[:60]}
    log("portability: packed %d, removed images %d, libraries %d, url props %d"
        % (len(packed), len(removed), len(libs), len(urls)))


def purge_orphans():
    total = {}
    for _ in range(6):
        n = 0
        for attr in ("meshes", "curves", "materials", "node_groups", "images", "textures", "fonts"):
            col = getattr(bpy.data, attr)
            for idb in list(col):
                if attr == "images" and idb.type in ("RENDER_RESULT", "COMPOSITING"):
                    continue
                if idb.users == 0 and not idb.use_fake_user:
                    col.remove(idb)
                    total[attr] = total.get(attr, 0) + 1
                    n += 1
        if n == 0:
            break
    INFO["purged"] = total
    log("purged orphans:", total)


def asset_counts(coll):
    obs = list(coll.all_objects)
    mesh_obs = [o for o in obs if o.type == "MESH"]
    meshes = {o.data.name: o.data for o in mesh_obs}
    return {"objects": len(obs), "mesh_objects": len(mesh_obs), "unique_meshes": len(meshes),
            "verts_unique": sum(len(m.vertices) for m in meshes.values()),
            "faces_unique": sum(len(m.polygons) for m in meshes.values()),
            "verts_instanced": sum(len(o.data.vertices) for o in mesh_obs),
            "materials": len({m.name for o in mesh_obs for m in o.data.materials if m})}


# -------------------------------------------------------------------- main
def main():
    global ROOT_OB
    a = args()
    if a["base"]:
        cur = os.path.normcase(os.path.abspath(bpy.data.filepath)) if bpy.data.filepath else ""
        if os.path.normcase(os.path.abspath(a["base"])) != cur:
            bpy.ops.wm.open_mainfile(filepath=a["base"])
    src = bpy.data.filepath
    if not src:
        raise RuntimeError("no base file loaded: put the r00 .blend before --python or pass --base")
    sh = sha256(src)
    log("base:", src, sh)
    if sh != BASE_SHA:
        raise RuntimeError("base SHA mismatch: %s (expected %s)" % (sh, BASE_SHA))
    scene = bpy.data.scenes.get(SCENE_NAME)
    coll = bpy.data.collections.get(COLL)
    root = bpy.data.objects.get(ROOT)
    if scene is None or coll is None or root is None:
        raise RuntimeError("scene, collection or root missing")
    ROOT_OB = root
    if root.parent is not None or not _is_identity(root.matrix_basis):
        INFO["warnings"].append("root is not at identity")
    if a["inv"]:
        write_inventory(a["inv"], coll)
    make_materials()
    flatten_to_root(coll, root)
    old = measure_old_levels(coll)
    delete_old_shell(coll)
    for nm in KEEP_NAMES:
        if bpy.data.objects.get(nm) is not None:
            HANDLED.add(nm)
    pz = bpy.data.objects.get("KNOY_Plaza_Paving_And_Site")
    if pz is not None and pz.type == "MESH":      # tone the plaza down so it no longer reads as a plinth
        MATS["plaza"] = principled("KNOY2_Plaza_Concrete_MidGrey", (0.30, 0.295, 0.28), 0.9)
        pz.data.materials.clear()
        pz.data.materials.append(MATS["plaza"])
        log("plaza: material -> KNOY2_Plaza_Concrete_MidGrey")
    relevel_stairs(coll, root, old)
    process_partitions(coll, root)
    glass_clearance()
    for ob in list(bpy.data.objects):
        if ob.name.startswith("KNOY_Illustrative_Door_"):
            delete_object(ob, "superseded by the ground floor doors traced to the new partitions")
    relevel_doors_fixtures(coll, root, old)
    rebuild_columns()
    new = []
    for fn in (build_walls, build_windows, build_entrance, build_recess, build_letters, build_site,
               build_roofs, build_roof_equipment, build_slabs, build_ceilings, build_elevator, build_lobby,
               build_lab_benches, build_specialties, build_penthouse):
        res = fn(coll, root)
        new.extend(res)
        log("%s: %d objects" % (fn.__name__, len(res)))
    for ob in new:
        HANDLED.add(ob.name)
        INFO["created"].append(ob.name)
    flatten_to_root(coll, root)
    clean_portability()
    purge_orphans()
    for ob in coll.all_objects:
        if ob == root or ob.name in HANDLED:
            continue
        e = {"name": ob.name, "type": ob.type}
        try:
            e["bbox"] = _rbb(world_bbox(ob))
        except Exception:  # noqa: BLE001
            pass
        INFO["untouched"].append(e)
    INFO["counts"] = asset_counts(coll)
    fo = []
    for ob in sorted(coll.all_objects, key=lambda o: o.name):
        e = {"name": ob.name, "type": ob.type}
        if ob.type == "MESH":
            e["verts"] = len(ob.data.vertices)
            e["mesh"] = ob.data.name
        try:
            e["bbox"] = _rbb(world_bbox(ob))
        except Exception:  # noqa: BLE001
            pass
        fo.append(e)
    INFO["final_objects"] = fo
    INFO["stair_rects"] = STAIR_RECTS
    INFO["column_rects"] = len(COL_RECTS)
    INFO["partition_rects"] = {str(k): len(v) for k, v in PART_RECTS.items()}
    log("counts:", INFO["counts"])
    meta = {"revision": REV, "base_sha256": BASE_SHA, "base_file": src}
    if a["log"]:
        _write_json(a["log"], dict(INFO, log=LOG, **meta))
    if a["dry"]:
        log("dry run: not saved")
        return
    out = a["out"]
    if not out:
        raise RuntimeError("--out is required unless --dry")
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    try:
        bpy.ops.file.pack_all()
    except Exception as ex:  # noqa: BLE001
        log("pack_all:", ex)
    try:
        bpy.ops.wm.save_as_mainfile(filepath=out, compress=True)
    except TypeError:
        bpy.ops.wm.save_as_mainfile(filepath=out)
    sh2 = sha256(out)
    size = os.path.getsize(out)
    log("saved:", out, sh2, size)
    if a["log"]:
        _write_json(a["log"], dict(INFO, log=LOG, out=out, out_sha256=sh2, out_bytes=size, **meta))


if __name__ == "__main__":
    main()
