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
    out = {"base": None, "out": None}
    i = 0
    while i < len(argv):
        if argv[i] in ("--base", "--out"):
            out[argv[i][2:]] = argv[i + 1]
            i += 2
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
    br.inputs["Color1"].default_value = (0.25, 0.085, 0.055, 1)
    br.inputs["Color2"].default_value = (0.205, 0.068, 0.045, 1)
    br.inputs["Mortar"].default_value = (0.35, 0.32, 0.29, 1)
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
    L.new(br.outputs["Color"], mix.inputs[6])
    L.new(noise.outputs["Color"], mix.inputs[7])
    L.new(mix.outputs[2], b.inputs["Base Color"])
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.15
    bump.invert = True
    L.new(br.outputs["Fac"], bump.inputs["Height"])
    L.new(bump.outputs["Normal"], b.inputs["Normal"])
    L.new(b.outputs[0], out.inputs[0])
    m.diffuse_color = (0.25, 0.085, 0.055, 1)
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


def mat_checker(name, c1, c2, scale, rough=0.5):
    m, nt, out = _new_mat(name)
    L = nt.links
    b = nt.nodes.new("ShaderNodeBsdfPrincipled")
    b.inputs["Roughness"].default_value = rough
    ch = nt.nodes.new("ShaderNodeTexChecker")
    ch.inputs["Color1"].default_value = (*c1, 1)
    ch.inputs["Color2"].default_value = (*c2, 1)
    ch.inputs["Scale"].default_value = scale
    L.new(uv_node(nt), ch.inputs["Vector"])
    L.new(ch.outputs["Color"], b.inputs["Base Color"])
    L.new(b.outputs[0], out.inputs[0])
    m.diffuse_color = (*c1, 1)
    return m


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
    M["bronze"] = principled("KNOY2_Metal_DarkBronze", (0.05, 0.035, 0.025), 0.4, 0.6)
    M["glass"] = mat_glass()
    M["membrane"] = principled("KNOY2_Roof_Membrane_LightGrey", (0.55, 0.55, 0.53), 0.9)
    M["paint"] = principled("KNOY2_Interior_Paint_Warm", (0.70, 0.68, 0.62), 0.85)
    M["vct"] = mat_checker("KNOY2_Floor_VCT", (0.56, 0.54, 0.49), (0.44, 0.42, 0.38), 1 / 0.305, 0.45)
    M["terrazzo"] = mat_speckle("KNOY2_Floor_Terrazzo", (0.60, 0.57, 0.52), (0.25, 0.22, 0.2), 60.0, 0.3)
    M["ceiling"] = mat_grid_ceiling()
    M["troffer"] = principled("KNOY2_Light_Troffer", (0.9, 0.9, 0.88), 0.4, 0.0,
                              emit=(1.0, 0.97, 0.9), emit_strength=0.9)
    M["concrete"] = principled("KNOY2_Concrete", (0.46, 0.45, 0.42), 0.9)
    M["pv"] = principled("KNOY2_PV_Module", (0.018, 0.025, 0.05), 0.15, 0.2)
    M["alu"] = principled("KNOY2_Aluminium_Silver", (0.72, 0.72, 0.74), 0.35, 1.0)
    M["thermal"] = principled("KNOY2_SolarThermal_Collector", (0.03, 0.03, 0.035), 0.25, 0.3)
    M["rtu"] = principled("KNOY2_RTU_Metal", (0.62, 0.62, 0.6), 0.5, 0.4)
    M["white_unit"] = principled("KNOY2_Rooftop_Unit_White", (0.8, 0.8, 0.78), 0.5, 0.1)
    M["paver"] = principled("KNOY2_Roof_Pavers", (0.5, 0.48, 0.45), 0.85)
    M["rail"] = principled("KNOY2_Rail_Black", (0.02, 0.02, 0.02), 0.45, 0.5)
    M["letters"] = principled("KNOY2_Letters_BrushedAluminium", (0.8, 0.8, 0.82), 0.28, 1.0)
    M["limestone"] = principled("KNOY2_Limestone_Cap", (0.6, 0.56, 0.48), 0.75)
    M["soffit"] = principled("KNOY2_Soffit_Pale", (0.72, 0.69, 0.62), 0.8)
    M["locker"] = principled("KNOY2_Locker_Blue", (0.04, 0.10, 0.32), 0.45, 0.3)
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
