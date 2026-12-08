"""Build Maclure Cooperative (128 Wiggins St., Purdue GIS FID 822) — Second Pass.

Exact 12-vertex GIS FID 822 footprint in local coordinates centered on
placement_origin_xy_m = [588.724845, -56.856275], corrected 90 deg so the hero
front facade, raised wooden deck, cross-gable, SE covered entry porch, steps,
and 'MACLURE est. 1966' garden boulder face SOUTH toward Wiggins Street (with
Chauncey Avenue along the West). Calibrated to Indiana 2018 3DEP 5-ft LiDAR
NDHM (main ridges 11.10 m, brick chimney 12.15 m, eaves 6.95 m, SE porch roof
3.36 m) and all 39 official exterior & interior virtual-tour photos across 4
walkable levels (Basement, 1F, 2F, 3F Cold Air Dorm).

Run with Blender 5.3:
  blender --background --threads 2 --python modular/buildings/build_maclure_cooperative_second_pass.py
"""
from __future__ import annotations

import json
import math
import os
import bmesh
import bpy
from mathutils import Euler, Matrix, Vector

ASSET_ID = "maclure_cooperative"
SCENE_NAME = f"Building_{ASSET_ID}"
COLL_NAME = f"Asset_{ASSET_ID}"
ROOT_NAME = f"AssetRoot_{ASSET_ID}"

GIS_PATH = os.path.join("audit", "maclure_cooperative", "second_pass", "sources", "official_gis_fid822.geojson")
TEX_DIR = os.path.join("audit", "maclure_cooperative", "second_pass", "textures")
OUT_BLEND = os.path.join("modular", "buildings", f"{ASSET_ID}.blend")

LAT0, LON0 = 40.4274, -86.9137
LON_SCALE = 111412.84 * math.cos(math.radians(LAT0))
LAT_SCALE = 111040.0

# Exact vertical datum (meters, local grade = 0.000)
Z_GRADE = 0.000
Z_BSM_BOT = -2.150
Z_BSM = -1.950
Z_BSM_CLG = 0.560
Z_DECK = 0.660
Z_F1 = 0.760
Z_F1_CLG = 3.720
Z_F2 = 3.920
Z_F2_CLG = 6.680
Z_F3 = 6.880
Z_EAVE = 6.950
Z_F3_CLG = 9.420
Z_RIDGE = 11.100
Z_CHIM = 12.150


def load_gis_ring():
    with open(GIS_PATH, "r", encoding="utf-8-sig") as f:
        data = json.load(f)
    feat = next(ft for ft in data["features"] if int(ft["properties"]["FID"]) == 822)
    ll = feat["geometry"]["coordinates"][0]
    if ll[0] == ll[-1]:
        ll = ll[:-1]
    pts = [((lon - LON0) * LON_SCALE, (lat - LAT0) * LAT_SCALE) for lon, lat in ll]
    a2 = cx = cy = 0.0
    for i, (x1, y1) in enumerate(pts):
        x2, y2 = pts[(i + 1) % len(pts)]
        c = x1 * y2 - x2 * y1
        a2 += c
        cx += (x1 + x2) * c
        cy += (y1 + y2) * c
    ox, oy = cx / (3.0 * a2), cy / (3.0 * a2)
    ring = [(x - ox, y - oy) for x, y in pts]
    return ring, (ox, oy)


# ---------------------------------------------------------------------------
# Mesh accumulator (clean semantic procedural PBR meshes, zero SAT collisions)
# ---------------------------------------------------------------------------
class MeshGroup:
    def __init__(self, name: str):
        self.name = name
        self.bm = bmesh.new()
        self.uv = self.bm.loops.layers.uv.new("UVMap")
        self.mats: list[bpy.types.Material] = []
        self.mat_idx: dict[str, int] = {}

    def slot(self, mat: bpy.types.Material) -> int:
        if mat.name not in self.mat_idx:
            self.mat_idx[mat.name] = len(self.mats)
            self.mats.append(mat)
        return self.mat_idx[mat.name]

    def box(self, x0, x1, y0, y1, z0, z1, mat, uv_scale=1.0):
        if x1 - x0 < 1e-4 or y1 - y0 < 1e-4 or z1 - z0 < 1e-4:
            return
        si = self.slot(mat)
        vs = [
            self.bm.verts.new((x0, y0, z0)),
            self.bm.verts.new((x1, y0, z0)),
            self.bm.verts.new((x1, y1, z0)),
            self.bm.verts.new((x0, y1, z0)),
            self.bm.verts.new((x0, y0, z1)),
            self.bm.verts.new((x1, y0, z1)),
            self.bm.verts.new((x1, y1, z1)),
            self.bm.verts.new((x0, y1, z1)),
        ]
        fspecs = [
            ((0, 3, 2, 1), "z"),
            ((4, 5, 6, 7), "z"),
            ((0, 1, 5, 4), "x"),
            ((2, 3, 7, 6), "x"),
            ((1, 2, 6, 5), "y"),
            ((3, 0, 4, 7), "y"),
        ]
        for idxs, ax in fspecs:
            f = self.bm.faces.new([vs[i] for i in idxs])
            f.material_index = si
            for lp in f.loops:
                co = lp.vert.co
                if ax == "z":
                    lp[self.uv].uv = (co.x * uv_scale, co.y * uv_scale)
                elif ax == "x":
                    lp[self.uv].uv = (co.x * uv_scale, co.z * uv_scale)
                else:
                    lp[self.uv].uv = (co.y * uv_scale, co.z * uv_scale)

    def quad(self, p0, p1, p2, p3, mat, uvs=None):
        si = self.slot(mat)
        vs = [self.bm.verts.new(p) for p in (p0, p1, p2, p3)]
        f = self.bm.faces.new(vs)
        f.material_index = si
        if uvs is None:
            uvs = ((0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0))
        for lp, uv in zip(f.loops, uvs):
            lp[self.uv].uv = uv
        return f

    def poly(self, pts, mat, uv_axis="auto"):
        if len(pts) < 3:
            return None
        si = self.slot(mat)
        vs = [self.bm.verts.new(p) for p in pts]
        try:
            f = self.bm.faces.new(vs)
        except ValueError:
            return None
        f.material_index = si
        n = f.normal
        ax = uv_axis
        if ax == "auto":
            if abs(n.z) >= max(abs(n.x), abs(n.y)):
                ax = "z"
            elif abs(n.y) >= abs(n.x):
                ax = "x"
            else:
                ax = "y"
        for lp in f.loops:
            co = lp.vert.co
            if ax == "z":
                lp[self.uv].uv = (co.x, co.y)
            elif ax == "x":
                lp[self.uv].uv = (co.x, co.z)
            else:
                lp[self.uv].uv = (co.y, co.z)
        return f

    def prism(self, ring_xy, z0, z1, mat, cap_bot=True, cap_top=True):
        if len(ring_xy) < 3 or z1 <= z0:
            return
        si = self.slot(mat)
        bot = [self.bm.verts.new((x, y, z0)) for x, y in ring_xy]
        top = [self.bm.verts.new((x, y, z1)) for x, y in ring_xy]
        n = len(ring_xy)
        for i in range(n):
            j = (i + 1) % n
            f = self.bm.faces.new((bot[i], bot[j], top[j], top[i]))
            f.material_index = si
            for lp in f.loops:
                co = lp.vert.co
                lp[self.uv].uv = (co.x + co.y, co.z)
        if cap_bot:
            fb = self.bm.faces.new(list(reversed(bot)))
            fb.material_index = si
            for lp in fb.loops:
                lp[self.uv].uv = (lp.vert.co.x, lp.vert.co.y)
        if cap_top:
            ft = self.bm.faces.new(top)
            ft.material_index = si
            for lp in ft.loops:
                lp[self.uv].uv = (lp.vert.co.x, lp.vert.co.y)

    def cyl(self, a, b, r, mat, segs=12, r_top=None, cap=True):
        va, vb = Vector(a), Vector(b)
        d = vb - va
        L = d.length
        if L < 1e-4 or r < 1e-4:
            return
        si = self.slot(mat)
        rt = r if r_top is None else r_top
        ret = bmesh.ops.create_cone(
            self.bm,
            cap_ends=cap,
            cap_tris=False,
            segments=segs,
            radius1=r,
            radius2=rt,
            depth=L,
        )
        rot = d.normalized().to_track_quat("Z", "Y").to_matrix().to_4x4()
        mat4 = Matrix.Translation((va + vb) * 0.5) @ rot
        bmesh.ops.transform(self.bm, matrix=mat4, verts=ret["verts"])
        vset = set(ret["verts"])
        for f in self.bm.faces:
            if all(v in vset for v in f.verts):
                f.material_index = si
                f.smooth = True

    def box_rot(self, center, dims, euler_xyz, mat):
        si = self.slot(mat)
        ret = bmesh.ops.create_cube(self.bm, size=1.0)
        sx, sy, sz = dims
        S = Matrix.Diagonal((sx, sy, sz, 1.0))
        R = Euler(euler_xyz, "XYZ").to_matrix().to_4x4()
        T = Matrix.Translation(Vector(center))
        bmesh.ops.transform(self.bm, matrix=T @ R @ S, verts=ret["verts"])
        vset = set(ret["verts"])
        for f in self.bm.faces:
            if all(v in vset for v in f.verts):
                f.material_index = si

    def ico(self, center, scale_xyz, mat, subdiv=2, smooth=True, seed=0):
        si = self.slot(mat)
        ret = bmesh.ops.create_icosphere(self.bm, subdivisions=subdiv, radius=1.0)
        sx, sy, sz = scale_xyz
        cx, cy, cz = center
        for idx, v in enumerate(ret["verts"]):
            ang = idx * 1.618 + seed * 3.17
            jit = 1.0 + 0.14 * math.sin(ang * 2.3) * math.cos(ang * 1.7)
            v.co.x = cx + v.co.x * sx * jit
            v.co.y = cy + v.co.y * sy * jit
            v.co.z = cz + v.co.z * sz * jit
        vset = set(ret["verts"])
        for f in self.bm.faces:
            if all(v in vset for v in f.verts):
                f.material_index = si
                f.smooth = smooth

    def wall_seg(self, p0, p1, z0, z1, thick, mat, openings=None, inward_sign=1.0, offset_in=0.0):
        """Extrude an oriented wall segment along p0->p1 inward with exact rectangular cutouts.

        openings: list of (s0, s1, oz0, oz1) in meters along edge [0..L] and world Z.
        inward_sign: +1 if left normal (-dy, dx) points inward, -1 if right normal points inward.
        """
        dx, dy = p1[0] - p0[0], p1[1] - p0[1]
        L = math.hypot(dx, dy)
        if L < 1e-4 or z1 <= z0:
            return
        tx, ty = dx / L, dy / L
        nx, ny = -ty * inward_sign, tx * inward_sign  # inward normal

        def pt(s, d, z):
            return (p0[0] + tx * s + nx * (offset_in + d), p0[1] + ty * s + ny * (offset_in + d), z)

        def add_sub(sa, sb, za, zb):
            if sb - sa < 1e-4 or zb - za < 1e-4:
                return
            si = self.slot(mat)
            # 8 corners: outer (d=0) and inner (d=thick)
            v000 = self.bm.verts.new(pt(sa, 0.0, za))
            v100 = self.bm.verts.new(pt(sb, 0.0, za))
            v101 = self.bm.verts.new(pt(sb, 0.0, zb))
            v001 = self.bm.verts.new(pt(sa, 0.0, zb))
            v010 = self.bm.verts.new(pt(sa, thick, za))
            v110 = self.bm.verts.new(pt(sb, thick, za))
            v111 = self.bm.verts.new(pt(sb, thick, zb))
            v011 = self.bm.verts.new(pt(sa, thick, zb))
            # Orientation ensures outward-pointing normals
            if inward_sign > 0:
                quads = [
                    (v000, v100, v101, v001),  # outer face
                    (v110, v010, v011, v111),  # inner face
                    (v010, v000, v001, v011),  # start jamb
                    (v100, v110, v111, v101),  # end jamb
                    (v001, v101, v111, v011),  # top
                    (v010, v110, v100, v000),  # bottom
                ]
            else:
                quads = [
                    (v100, v000, v001, v101),  # outer face
                    (v010, v110, v111, v011),  # inner face
                    (v000, v010, v011, v001),  # start jamb
                    (v110, v100, v101, v111),  # end jamb
                    (v101, v001, v011, v111),  # top
                    (v110, v010, v000, v100),  # bottom
                ]
            for q in quads:
                f = self.bm.faces.new(q)
                f.material_index = si
                for lp in f.loops:
                    co = lp.vert.co
                    lp[self.uv].uv = (co.x + co.y, co.z)

        if not openings:
            add_sub(0.0, L, z0, z1)
            return

        # Clip & sort openings along s
        ops = []
        for s0, s1, oz0, oz1 in openings:
            cs0, cs1 = max(0.0, s0), min(L, s1)
            cz0, cz1 = max(z0, oz0), min(z1, oz1)
            if cs1 - cs0 > 0.02 and cz1 - cz0 > 0.02:
                ops.append((cs0, cs1, cz0, cz1))
        if not ops:
            add_sub(0.0, L, z0, z1)
            return

        # Exact 2D rectilinear grid partition in (s, z) -> zero overlapping faces
        s_cuts = sorted({0.0, L} | {s for op in ops for s in (op[0], op[1])})
        z_cuts = sorted({z0, z1} | {z for op in ops for z in (op[2], op[3])})
        for i in range(len(s_cuts) - 1):
            sa, sb = s_cuts[i], s_cuts[i + 1]
            if sb - sa < 1e-4:
                continue
            sm = 0.5 * (sa + sb)
            # Merge contiguous solid Z runs in this strip
            run_z0 = None
            for j in range(len(z_cuts) - 1):
                za, zb = z_cuts[j], z_cuts[j + 1]
                if zb - za < 1e-4:
                    continue
                zm = 0.5 * (za + zb)
                in_op = any(o[0] < sm < o[1] and o[2] < zm < o[3] for o in ops)
                if not in_op:
                    if run_z0 is None:
                        run_z0 = za
                else:
                    if run_z0 is not None:
                        add_sub(sa, sb, run_z0, za)
                        run_z0 = None
            if run_z0 is not None:
                add_sub(sa, sb, run_z0, z_cuts[-1])

    def build(self, col, root):
        bmesh.ops.recalc_face_normals(self.bm, faces=self.bm.faces)
        mesh = bpy.data.meshes.new(self.name + "_Mesh")
        self.bm.to_mesh(mesh)
        self.bm.free()
        for m in self.mats:
            mesh.materials.append(m)
        mesh.update()
        obj = bpy.data.objects.new(self.name, mesh)
        col.objects.link(obj)
        obj.parent = root
        return obj


# ---------------------------------------------------------------------------
# Portable Procedural PBR + Packed RGBA Materials
# ---------------------------------------------------------------------------
def _wall_uv(nt, tc):
    """Map Object (X+Y, Z) so horizontal courses wrap all 4 vertical walls cleanly."""
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    add = nt.nodes.new("ShaderNodeMath")
    add.operation = "ADD"
    comb = nt.nodes.new("ShaderNodeCombineXYZ")
    nt.links.new(tc.outputs["Object"], sep.inputs["Vector"])
    nt.links.new(sep.outputs["X"], add.inputs[0])
    nt.links.new(sep.outputs["Y"], add.inputs[1])
    nt.links.new(add.outputs["Value"], comb.inputs["X"])
    nt.links.new(sep.outputs["Z"], comb.inputs["Y"])
    return comb.outputs["Vector"]


def make_materials():
    M = {}

    def pbr(name, col, rough=0.65, metal=0.0, spec=0.4, noise_scale=0.0, bump_str=0.0, var=0.05):
        m = bpy.data.materials.new(name)
        m.use_nodes = True
        nt = m.node_tree
        bs = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
        bs.inputs["Base Color"].default_value = (*col, 1.0)
        bs.inputs["Roughness"].default_value = rough
        bs.inputs["Metallic"].default_value = metal
        if "Specular IOR Level" in bs.inputs:
            bs.inputs["Specular IOR Level"].default_value = spec
        if noise_scale > 0.0:
            tc = nt.nodes.new("ShaderNodeTexCoord")
            ns = nt.nodes.new("ShaderNodeTexNoise")
            ns.inputs["Scale"].default_value = noise_scale
            ns.inputs["Detail"].default_value = 5.0
            ns.inputs["Roughness"].default_value = 0.6
            nt.links.new(tc.outputs["Object"], ns.inputs["Vector"])
            mix = nt.nodes.new("ShaderNodeMix")
            mix.data_type = "RGBA"
            c1 = tuple(max(0.0, c * (1.0 - var)) for c in col)
            c2 = tuple(min(1.0, c * (1.0 + var)) for c in col)
            mix.inputs["A"].default_value = (*c1, 1.0)
            mix.inputs["B"].default_value = (*c2, 1.0)
            nt.links.new(ns.outputs["Fac"], mix.inputs["Factor"])
            nt.links.new(mix.outputs["Result"], bs.inputs["Base Color"])
            if bump_str > 0.0:
                bp = nt.nodes.new("ShaderNodeBump")
                bp.inputs["Strength"].default_value = bump_str
                bp.inputs["Distance"].default_value = 0.015
                nt.links.new(ns.outputs["Fac"], bp.inputs["Height"])
                nt.links.new(bp.outputs["Normal"], bs.inputs["Normal"])
        M[name] = m
        return m

    # 1. White horizontal Victorian clapboard siding
    m = bpy.data.materials.new("MC_Siding_White")
    m.use_nodes = True
    nt = m.node_tree
    bs = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    bs.inputs["Roughness"].default_value = 0.56
    tc = nt.nodes.new("ShaderNodeTexCoord")
    wuv = _wall_uv(nt, tc)
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(wuv, sep.inputs["Vector"])
    # Clean horizontal lap boards every 0.145 m
    mul = nt.nodes.new("ShaderNodeMath")
    mul.operation = "MULTIPLY"
    mul.inputs[1].default_value = 1.0 / 0.145
    nt.links.new(sep.outputs["Y"], mul.inputs[0])
    frac = nt.nodes.new("ShaderNodeMath")
    frac.operation = "FRACT"
    nt.links.new(mul.outputs["Value"], frac.inputs[0])
    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].position = 0.0
    cr.color_ramp.elements[0].color = (0.48, 0.47, 0.45, 1.0)  # subtle shadow line under lap
    e1 = cr.color_ramp.elements.new(0.11)
    e1.color = (0.88, 0.87, 0.84, 1.0)
    cr.color_ramp.elements[1].position = 1.0
    cr.color_ramp.elements[1].color = (0.94, 0.93, 0.90, 1.0)
    nt.links.new(frac.outputs["Value"], cr.inputs["Fac"])
    nt.links.new(cr.outputs["Color"], bs.inputs["Base Color"])
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.24
    bp.inputs["Distance"].default_value = 0.014
    nt.links.new(frac.outputs["Value"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], bs.inputs["Normal"])
    M["MC_Siding_White"] = m

    # 2. Charcoal architectural asphalt shingles (deep weathered slate-charcoal matching img-6426.jpg)
    m = bpy.data.materials.new("MC_Roof_Shingle")
    m.use_nodes = True
    nt = m.node_tree
    bs = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    bs.inputs["Roughness"].default_value = 0.88
    if "Specular IOR Level" in bs.inputs:
        bs.inputs["Specular IOR Level"].default_value = 0.16
    tc = nt.nodes.new("ShaderNodeTexCoord")
    brk = nt.nodes.new("ShaderNodeTexBrick")
    brk.inputs["Color1"].default_value = (0.048, 0.054, 0.064, 1.0)
    brk.inputs["Color2"].default_value = (0.095, 0.104, 0.118, 1.0)
    brk.inputs["Mortar"].default_value = (0.022, 0.025, 0.030, 1.0)
    brk.inputs["Scale"].default_value = 1.0
    brk.inputs["Brick Width"].default_value = 0.34
    brk.inputs["Row Height"].default_value = 0.15
    brk.inputs["Mortar Size"].default_value = 0.012
    nt.links.new(tc.outputs["UV"], brk.inputs["Vector"])
    nt.links.new(brk.outputs["Color"], bs.inputs["Base Color"])
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.28
    bp.inputs["Distance"].default_value = 0.015
    nt.links.new(brk.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], bs.inputs["Normal"])
    M["MC_Roof_Shingle"] = m

    # 3. Red-brick chimney (horizontal courses on all 4 sides)
    m = bpy.data.materials.new("MC_Chimney_Brick")
    m.use_nodes = True
    nt = m.node_tree
    bs = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    bs.inputs["Roughness"].default_value = 0.86
    tc = nt.nodes.new("ShaderNodeTexCoord")
    wuv = _wall_uv(nt, tc)
    brk = nt.nodes.new("ShaderNodeTexBrick")
    brk.inputs["Color1"].default_value = (0.28, 0.088, 0.048, 1.0)
    brk.inputs["Color2"].default_value = (0.17, 0.052, 0.030, 1.0)
    brk.inputs["Mortar"].default_value = (0.42, 0.40, 0.37, 1.0)
    brk.inputs["Scale"].default_value = 1.0
    brk.inputs["Brick Width"].default_value = 0.21
    brk.inputs["Row Height"].default_value = 0.068
    brk.inputs["Mortar Size"].default_value = 0.009
    nt.links.new(wuv, brk.inputs["Vector"])
    nt.links.new(brk.outputs["Color"], bs.inputs["Base Color"])
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.26
    bp.inputs["Distance"].default_value = 0.012
    nt.links.new(brk.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], bs.inputs["Normal"])
    M["MC_Chimney_Brick"] = m

    # 4. Thin-sheet non-TIR glazing (Architectural Cycles glass)
    m = bpy.data.materials.new("MC_Glass_Exterior")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    mix = nt.nodes.new("ShaderNodeMixShader")
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    tr.inputs["Color"].default_value = (0.86, 0.91, 0.93, 1.0)
    gl = nt.nodes.new("ShaderNodeBsdfGlossy")
    gl.inputs["Color"].default_value = (0.90, 0.94, 0.97, 1.0)
    gl.inputs["Roughness"].default_value = 0.04
    lp = nt.nodes.new("ShaderNodeLightPath")
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.16
    # Shadow rays pass cleanly through glass; camera rays see subtle sky reflection + clear interior!
    m_sh = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(lw.outputs["Facing"], mix.inputs["Fac"])
    nt.links.new(tr.outputs["BSDF"], mix.inputs[1])
    nt.links.new(gl.outputs["BSDF"], mix.inputs[2])
    nt.links.new(lp.outputs["Is Shadow Ray"], m_sh.inputs["Fac"])
    nt.links.new(mix.outputs["Shader"], m_sh.inputs[1])
    nt.links.new(tr.outputs["BSDF"], m_sh.inputs[2])
    nt.links.new(m_sh.outputs["Shader"], out.inputs["Surface"])
    M["MC_Glass_Exterior"] = m

    # 5. White Subway Tile (Kitchen backsplash & fireplace surround)
    m = bpy.data.materials.new("MC_Subway_Tile")
    m.use_nodes = True
    nt = m.node_tree
    bs = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    bs.inputs["Roughness"].default_value = 0.18
    tc = nt.nodes.new("ShaderNodeTexCoord")
    wuv = _wall_uv(nt, tc)
    brk = nt.nodes.new("ShaderNodeTexBrick")
    brk.inputs["Color1"].default_value = (0.90, 0.90, 0.88, 1.0)
    brk.inputs["Color2"].default_value = (0.86, 0.86, 0.84, 1.0)
    brk.inputs["Mortar"].default_value = (0.52, 0.52, 0.50, 1.0)
    brk.inputs["Scale"].default_value = 1.0
    brk.inputs["Brick Width"].default_value = 0.16
    brk.inputs["Row Height"].default_value = 0.075
    brk.inputs["Mortar Size"].default_value = 0.005
    nt.links.new(wuv, brk.inputs["Vector"])
    nt.links.new(brk.outputs["Color"], bs.inputs["Base Color"])
    M["MC_Subway_Tile"] = m

    # 6. White painted brick (Basement BUM wall & Laundry)
    m = bpy.data.materials.new("MC_Brick_WhitePaint")
    m.use_nodes = True
    nt = m.node_tree
    bs = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    bs.inputs["Roughness"].default_value = 0.78
    tc = nt.nodes.new("ShaderNodeTexCoord")
    wuv = _wall_uv(nt, tc)
    brk = nt.nodes.new("ShaderNodeTexBrick")
    brk.inputs["Color1"].default_value = (0.85, 0.84, 0.81, 1.0)
    brk.inputs["Color2"].default_value = (0.79, 0.78, 0.75, 1.0)
    brk.inputs["Mortar"].default_value = (0.68, 0.67, 0.65, 1.0)
    brk.inputs["Scale"].default_value = 1.0
    brk.inputs["Brick Width"].default_value = 0.21
    brk.inputs["Row Height"].default_value = 0.070
    brk.inputs["Mortar Size"].default_value = 0.009
    nt.links.new(wuv, brk.inputs["Vector"])
    nt.links.new(brk.outputs["Color"], bs.inputs["Base Color"])
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.30
    bp.inputs["Distance"].default_value = 0.015
    nt.links.new(brk.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], bs.inputs["Normal"])
    M["MC_Brick_WhitePaint"] = m

    # 7. Exterior & Site Materials (calibrated for rich realistic color under physical Cycles sunlight!)
    pbr("MC_Trim_White", (0.91, 0.90, 0.87), rough=0.48)
    pbr("MC_Shutter_Burgundy", (0.135, 0.028, 0.022), rough=0.68, noise_scale=18.0, bump_str=0.12, var=0.10)
    pbr("MC_Deck_Cedar", (0.165, 0.036, 0.011), rough=0.66, noise_scale=14.0, bump_str=0.16, var=0.12)
    pbr("MC_Deck_DarkRail", (0.115, 0.024, 0.008), rough=0.64, noise_scale=14.0, bump_str=0.14, var=0.10)
    pbr("MC_Foundation", (0.34, 0.32, 0.29), rough=0.90, noise_scale=10.0, bump_str=0.24, var=0.12)
    pbr("MC_Flashing_Dark", (0.045, 0.048, 0.055), rough=0.45, metal=0.65)
    pbr("MC_Concrete", (0.48, 0.46, 0.42), rough=0.88, noise_scale=8.0, bump_str=0.16, var=0.10)
    pbr("MC_Boulder_Stone", (0.32, 0.31, 0.28), rough=0.90, noise_scale=8.0, bump_str=0.38, var=0.18)
    pbr("MC_Edging_Stone", (0.46, 0.44, 0.40), rough=0.90, noise_scale=12.0, bump_str=0.28, var=0.12)
    pbr("MC_Mulch_Dark", (0.035, 0.022, 0.013), rough=0.96, noise_scale=28.0, bump_str=0.38, var=0.18)
    pbr("MC_Grass_Lawn", (0.065, 0.145, 0.035), rough=0.94, noise_scale=14.0, bump_str=0.22, var=0.20)
    pbr("MC_Foliage_Green", (0.048, 0.135, 0.032), rough=0.82, noise_scale=18.0, bump_str=0.22, var=0.22)
    pbr("MC_Foliage_GrassTan", (0.24, 0.19, 0.085), rough=0.86, noise_scale=24.0, bump_str=0.18, var=0.16)
    pbr("MC_Flower_Pink", (0.66, 0.12, 0.36), rough=0.62)
    pbr("MC_Flower_Tulip", (0.76, 0.16, 0.04), rough=0.58)
    pbr("MC_Flower_Yellow", (0.80, 0.62, 0.06), rough=0.58)
    pbr("MC_Asphalt", (0.095, 0.100, 0.108), rough=0.92, noise_scale=22.0, bump_str=0.18, var=0.10)

    # 8. Interior Wall, Wood, Floor & Fabric Materials (Matched to 39 Official Tour Photos!)
    pbr("MC_Oak_Victorian", (0.34, 0.16, 0.052), rough=0.38, noise_scale=14.0, bump_str=0.08, var=0.12)
    pbr("MC_Walnut_Dark", (0.13, 0.068, 0.032), rough=0.36, noise_scale=14.0, bump_str=0.08, var=0.10)
    pbr("MC_Floor_Hardwood", (0.38, 0.21, 0.088), rough=0.36, noise_scale=12.0, bump_str=0.06, var=0.12)
    pbr("MC_Floor_GrayPlank", (0.24, 0.23, 0.21), rough=0.44, noise_scale=14.0, bump_str=0.06, var=0.10)
    # White ceramic foyer floor tile with crisp subtle square grout grid (01_1F!)
    mt = bpy.data.materials.new("MC_Tile_White")
    mt.use_nodes = True
    nt = mt.node_tree
    bs = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    bs.inputs["Roughness"].default_value = 0.24
    tc = nt.nodes.new("ShaderNodeTexCoord")
    brk = nt.nodes.new("ShaderNodeTexBrick")
    brk.offset = 0.0
    brk.inputs["Color1"].default_value = (0.89, 0.87, 0.83, 1.0)
    brk.inputs["Color2"].default_value = (0.86, 0.84, 0.80, 1.0)
    brk.inputs["Mortar"].default_value = (0.42, 0.39, 0.36, 1.0)
    brk.inputs["Scale"].default_value = 1.0
    brk.inputs["Brick Width"].default_value = 0.30
    brk.inputs["Row Height"].default_value = 0.30
    brk.inputs["Mortar Size"].default_value = 0.008
    nt.links.new(tc.outputs["Object"], brk.inputs["Vector"])
    nt.links.new(brk.outputs["Color"], bs.inputs["Base Color"])
    M["MC_Tile_White"] = mt
    pbr("MC_Tile_RoseM", (0.58, 0.34, 0.31), rough=0.30)
    pbr("MC_Tile_Slate", (0.14, 0.15, 0.16), rough=0.40, noise_scale=10.0, bump_str=0.08, var=0.08)
    pbr("MC_Wall_Cream", (0.88, 0.85, 0.79), rough=0.80, noise_scale=8.0, bump_str=0.04, var=0.03)
    pbr("MC_Wall_Sage", (0.58, 0.74, 0.67), rough=0.78, noise_scale=8.0, bump_str=0.04, var=0.03)
    pbr("MC_Wall_Blush", (0.86, 0.56, 0.52), rough=0.78, noise_scale=8.0, bump_str=0.04, var=0.03)
    pbr("MC_Wall_KitchenGray", (0.64, 0.64, 0.60), rough=0.76)
    pbr("MC_Wall_SkyBlue", (0.68, 0.79, 0.83), rough=0.72)
    pbr("MC_Wall_Lavender", (0.66, 0.63, 0.74), rough=0.78)
    pbr("MC_Wall_BlueGray", (0.62, 0.67, 0.70), rough=0.78)
    pbr("MC_Wall_BSM_Sage", (0.56, 0.65, 0.58), rough=0.72, noise_scale=16.0, bump_str=0.12, var=0.04)
    pbr("MC_CAD_Navy", (0.048, 0.065, 0.115), rough=0.72, noise_scale=18.0, bump_str=0.14, var=0.08)
    pbr("MC_Ceiling_White", (0.93, 0.92, 0.90), rough=0.86)
    pbr("MC_Cabinet_Gray", (0.34, 0.35, 0.33), rough=0.45)
    pbr("MC_Cabinet_White", (0.92, 0.91, 0.89), rough=0.40)
    pbr("MC_Quartz_White", (0.93, 0.92, 0.90), rough=0.16, noise_scale=12.0, var=0.04)
    pbr("MC_Stainless", (0.76, 0.78, 0.80), rough=0.24, metal=0.92)
    pbr("MC_Brass", (0.76, 0.58, 0.22), rough=0.26, metal=0.90)
    pbr("MC_Iron_Black", (0.065, 0.068, 0.072), rough=0.42, metal=0.78)
    pbr("MC_Radiator_Green", (0.06, 0.14, 0.11), rough=0.36, metal=0.65)
    pbr("MC_Radiator_White", (0.90, 0.89, 0.86), rough=0.34, metal=0.20)
    pbr("MC_BarnDoor_Olive", (0.21, 0.22, 0.14), rough=0.66)
    pbr("MC_Porcelain", (0.95, 0.95, 0.94), rough=0.12)
    pbr("MC_Mirror", (0.92, 0.94, 0.95), rough=0.02, metal=0.98)
    pbr("MC_Stall_Navy", (0.11, 0.13, 0.17), rough=0.46)
    pbr("MC_Carpet_Oatmeal", (0.56, 0.46, 0.38), rough=0.94, noise_scale=32.0, bump_str=0.16, var=0.12)
    pbr("MC_Rug_Cream", (0.86, 0.82, 0.74), rough=0.94, noise_scale=28.0, bump_str=0.14, var=0.08)
    pbr("MC_Rug_Navy", (0.12, 0.16, 0.36), rough=0.92, noise_scale=22.0, bump_str=0.12, var=0.10)
    pbr("MC_Fabric_Beige", (0.72, 0.64, 0.54), rough=0.88, noise_scale=20.0, var=0.06)
    pbr("MC_Fabric_Camel", (0.48, 0.29, 0.14), rough=0.86, noise_scale=22.0, bump_str=0.10, var=0.08)
    pbr("MC_Fabric_SageSofa", (0.44, 0.54, 0.49), rough=0.86, noise_scale=20.0, var=0.06)
    pbr("MC_Fabric_Blush", (0.74, 0.46, 0.48), rough=0.86)
    pbr("MC_Fabric_Navy", (0.14, 0.20, 0.34), rough=0.88)
    pbr("MC_Fabric_Teal", (0.24, 0.48, 0.50), rough=0.86)
    pbr("MC_Fabric_Curtain", (0.92, 0.91, 0.89), rough=0.82)
    pbr("MC_Shower_Curtain", (0.20, 0.14, 0.12), rough=0.84, noise_scale=12.0, var=0.18)
    pbr("MC_FireRed", (0.68, 0.08, 0.06), rough=0.32, metal=0.45)
    pbr("MC_Screen_Black", (0.025, 0.028, 0.032), rough=0.08)

    # Emissive fixture diffuser (warm architectural white)
    me = bpy.data.materials.new("MC_Fixture_Glow")
    me.use_nodes = True
    nt = me.node_tree
    bs = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    bs.inputs["Base Color"].default_value = (1.0, 0.96, 0.88, 1.0)
    bs.inputs["Emission Color"].default_value = (1.0, 0.95, 0.86, 1.0)
    bs.inputs["Emission Strength"].default_value = 3.2
    M["MC_Fixture_Glow"] = me

    # Packed RGBA image textures
    def img_mat(name, fname, use_alpha=False, emission=0.0, rough=0.55, no_shadow=False):
        m = bpy.data.materials.new(name)
        m.use_nodes = True
        nt = m.node_tree
        bs = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
        out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
        bs.inputs["Roughness"].default_value = rough
        img = bpy.data.images.load(os.path.abspath(os.path.join(TEX_DIR, fname)), check_existing=True)
        img.pack()
        tex = nt.nodes.new("ShaderNodeTexImage")
        tex.image = img
        tex.extension = "CLIP"
        nt.links.new(tex.outputs["Color"], bs.inputs["Base Color"])
        if use_alpha:
            nt.links.new(tex.outputs["Alpha"], bs.inputs["Alpha"])
        if emission > 0.0:
            nt.links.new(tex.outputs["Color"], bs.inputs["Emission Color"])
            bs.inputs["Emission Strength"].default_value = emission
        if no_shadow:
            lp = nt.nodes.new("ShaderNodeLightPath")
            tr = nt.nodes.new("ShaderNodeBsdfTransparent")
            mx = nt.nodes.new("ShaderNodeMixShader")
            nt.links.new(lp.outputs["Is Shadow Ray"], mx.inputs["Fac"])
            nt.links.new(bs.outputs["BSDF"], mx.inputs[1])
            nt.links.new(tr.outputs["BSDF"], mx.inputs[2])
            nt.links.new(mx.outputs["Shader"], out.inputs["Surface"])
        M[name] = m
        return m

    img_mat("MC_Tex_BoulderSign", "maclure_boulder_sign.png", use_alpha=True, rough=0.80, no_shadow=True)
    img_mat("MC_Tex_Tagboard", "maclure_tagboard.png", rough=0.45)
    img_mat("MC_Tex_Composite", "maclure_composite.png", rough=0.35)
    img_mat("MC_Tex_DutiesBoard", "maclure_duties_board.png", rough=0.72)
    img_mat("MC_Tex_WelcomeBoard", "maclure_welcome_board.png", rough=0.78)
    img_mat("MC_Tex_Chalkboard", "maclure_chalkboard.png", rough=0.82)
    img_mat("MC_Tex_ExitSign", "maclure_exit_sign.png", emission=2.6, rough=0.25)
    img_mat("MC_Tex_ArtHome", "maclure_art_home.png", rough=0.55)
    return M


def add_native_light(col, root, name, loc, energy, sx, sy, color=(1.0, 0.95, 0.86), rot=(0.0, 0.0, 0.0)):
    ld = bpy.data.lights.new(name, type="AREA")
    ld.energy = energy
    ld.shape = "RECTANGLE"
    ld.size = sx
    ld.size_y = sy
    ld.color = color
    lo = bpy.data.objects.new(name, ld)
    lo.location = loc
    lo.rotation_euler = rot
    # Invisible to camera/glossy/diffuse/transmission -> 100% clean Cycles architectural lighting
    lo.visible_camera = False
    lo.visible_glossy = False
    lo.visible_transmission = False
    lo.visible_volume_scatter = False
    col.objects.link(lo)
    lo.parent = root
    return lo


# ---------------------------------------------------------------------------
# Exact Mitered Offset Helper for 12-Vertex GIS Ring
# ---------------------------------------------------------------------------
def offset_ring_inward(ring, dist):
    """Return mitered inward-offset polygon of a simple closed 2D ring."""
    n = len(ring)
    signed_a = sum(ring[i][0] * ring[(i + 1) % n][1] - ring[(i + 1) % n][0] * ring[i][1] for i in range(n))
    sgn = 1.0 if signed_a > 0 else -1.0
    out = []
    for i in range(n):
        p_prev = ring[(i - 1) % n]
        p_cur = ring[i]
        p_next = ring[(i + 1) % n]
        d1x, d1y = p_cur[0] - p_prev[0], p_cur[1] - p_prev[1]
        L1 = max(math.hypot(d1x, d1y), 1e-6)
        n1x, n1y = -d1y / L1 * sgn, d1x / L1 * sgn
        d2x, d2y = p_next[0] - p_cur[0], p_next[1] - p_cur[1]
        L2 = max(math.hypot(d2x, d2y), 1e-6)
        n2x, n2y = -d2y / L2 * sgn, d2x / L2 * sgn
        # Intersect offset line 1 and offset line 2
        a1, b1 = n1x, n1y
        c1 = n1x * (p_cur[0] + n1x * dist) + n1y * (p_cur[1] + n1y * dist)
        a2, b2 = n2x, n2y
        c2 = n2x * (p_cur[0] + n2x * dist) + n2y * (p_cur[1] + n2y * dist)
        det = a1 * b2 - a2 * b1
        if abs(det) < 1e-5:
            out.append((p_cur[0] + n1x * dist, p_cur[1] + n1y * dist))
        else:
            ix = (c1 * b2 - c2 * b1) / det
            iy = (a1 * c2 - a2 * c1) / det
            # Clamp extreme sharp miters
            if math.hypot(ix - p_cur[0], iy - p_cur[1]) > dist * 3.0:
                mx, my = n1x + n2x, n1y + n2y
                ml = max(math.hypot(mx, my), 1e-6)
                out.append((p_cur[0] + mx / ml * dist, p_cur[1] + my / ml * dist))
            else:
                out.append((ix, iy))
    return out


def build_mitered_foundation(mg: MeshGroup, ring, z0, z1, thick, mat_ext, mat_int):
    """Closed mitered foundation prism matching exact 12 GIS vertices at Z=0 with zero corner SAT."""
    inner = offset_ring_inward(ring, thick)
    n = len(ring)
    si_e = mg.slot(mat_ext)
    si_i = mg.slot(mat_int)
    ob = [mg.bm.verts.new((x, y, z0)) for x, y in ring]
    ot = [mg.bm.verts.new((x, y, z1)) for x, y in ring]
    ib = [mg.bm.verts.new((x, y, z0)) for x, y in inner]
    it = [mg.bm.verts.new((x, y, z1)) for x, y in inner]
    for i in range(n):
        j = (i + 1) % n
        # Outer wall
        fe = mg.bm.faces.new((ob[j], ob[i], ot[i], ot[j]))
        fe.material_index = si_e
        for lp in fe.loops:
            lp[mg.uv].uv = (lp.vert.co.x + lp.vert.co.y, lp.vert.co.z)
        # Inner wall (white painted historic masonry inside basement!)
        fi = mg.bm.faces.new((ib[i], ib[j], it[j], it[i]))
        fi.material_index = si_i
        for lp in fi.loops:
            lp[mg.uv].uv = (lp.vert.co.x + lp.vert.co.y, lp.vert.co.z)
        # Top cap
        ft = mg.bm.faces.new((ot[i], it[i], it[j], ot[j]))
        ft.material_index = si_e
        for lp in ft.loops:
            lp[mg.uv].uv = (lp.vert.co.x, lp.vert.co.y)
        # Bottom cap
        fb = mg.bm.faces.new((ob[j], ib[j], ib[i], ob[i]))
        fb.material_index = si_e
        for lp in fb.loops:
            lp[mg.uv].uv = (lp.vert.co.x, lp.vert.co.y)


# ---------------------------------------------------------------------------
# Exterior Windows (1-over-1 Double-Hung + Burgundy Louvered Shutters) & Doors
# ---------------------------------------------------------------------------
def add_exterior_window(
    mg_trim: MeshGroup,
    mg_glass: MeshGroup,
    mg_shutter: MeshGroup,
    M,
    p0,
    p1,
    s_center,
    z0,
    z1,
    width,
    inward_sign,
    shutters=True,
    shutter_w=0.36,
    oak_inside=True,
    double_pane_h=False,
):
    """Build complete window assembly inside a cut opening along edge p0->p1."""
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    L = math.hypot(dx, dy)
    tx, ty = dx / L, dy / L
    nx, ny = -ty * inward_sign, tx * inward_sign  # inward normal

    def box_local(mg, s_a, s_b, d_a, d_b, za, zb, mat):
        """Build an oriented box in edge-local (s, d_inward, z) coordinates."""
        if s_b - s_a < 1e-4 or d_b - d_a < 1e-4 or zb - za < 1e-4:
            return
        si = mg.slot(mat)
        corners = [
            (s_a, d_a, za), (s_b, d_a, za), (s_b, d_b, za), (s_a, d_b, za),
            (s_a, d_a, zb), (s_b, d_a, zb), (s_b, d_b, zb), (s_a, d_b, zb),
        ]
        vs = [
            mg.bm.verts.new((p0[0] + tx * s + nx * d, p0[1] + ty * s + ny * d, z))
            for s, d, z in corners
        ]
        for q in (
            (0, 3, 2, 1), (4, 5, 6, 7),
            (0, 1, 5, 4), (2, 3, 7, 6),
            (1, 2, 6, 5), (3, 0, 4, 7),
        ):
            f = mg.bm.faces.new([vs[k] for k in q])
            f.material_index = si
            for lp in f.loops:
                co = lp.vert.co
                lp[mg.uv].uv = (co.x + co.y, co.z)

    s0 = s_center - width * 0.5
    s1 = s_center + width * 0.5
    m_trim = M["MC_Trim_White"]
    m_in = M["MC_Oak_Victorian"] if oak_inside else M["MC_Trim_White"]

    # 1. Single-plane thin-sheet glass (centered in wall cavity d=0.128..0.134, 100% unblocked)
    box_local(mg_glass, s0 + 0.042, s1 - 0.042, 0.126, 0.132, z0 + 0.042, z1 - 0.042, M["MC_Glass_Exterior"])

    # 2. Inner 4-sided reveal liner spanning wall cavity cleanly (d=0.010..0.268, clear of outer & inner wall faces!)
    box_local(mg_trim, s0 + 0.004, s0 + 0.040, 0.010, 0.268, z0 + 0.004, z1 - 0.004, m_in)
    box_local(mg_trim, s1 - 0.040, s1 - 0.004, 0.010, 0.268, z0 + 0.004, z1 - 0.004, m_in)
    box_local(mg_trim, s0 + 0.042, s1 - 0.042, 0.010, 0.268, z1 - 0.040, z1 - 0.004, m_in)
    box_local(mg_trim, s0 + 0.042, s1 - 0.042, 0.010, 0.268, z0 + 0.004, z0 + 0.040, m_in)

    # 3. Interior Victorian oak/painted casing frame (proud inside wall at d=0.272..0.296)
    cw = 0.095
    box_local(mg_trim, s0 - cw, s0 + 0.004, 0.272, 0.294, z0 - 0.020, z1 + cw + 0.010, m_in)
    box_local(mg_trim, s1 - 0.004, s1 + cw, 0.272, 0.294, z0 - 0.020, z1 + cw + 0.010, m_in)
    box_local(mg_trim, s0 + 0.006, s1 - 0.006, 0.272, 0.294, z1 - 0.002, z1 + cw + 0.010, m_in)
    # Interior window stool & apron
    box_local(mg_trim, s0 - cw - 0.02, s1 + cw + 0.02, 0.272, 0.320, z0 - 0.048, z0 - 0.022, m_in)

    # 4. Exterior white casing & projecting sill (proud outside wall at d=-0.036..-0.008)
    box_local(mg_trim, s0 - 0.085, s0 - 0.002, -0.034, -0.008, z0 - 0.010, z1 + 0.085, m_trim)
    box_local(mg_trim, s1 + 0.002, s1 + 0.085, -0.034, -0.008, z0 - 0.010, z1 + 0.085, m_trim)
    box_local(mg_trim, s0 - 0.000, s1 + 0.000, -0.034, -0.008, z1 + 0.002, z1 + 0.085, m_trim)
    box_local(mg_trim, s0 - 0.105, s1 + 0.105, -0.075, -0.008, z0 - 0.068, z0 - 0.012, m_trim)

    # 5. Crisp sash meeting rail (1-over-1 double-hung or 2-pane horizontal attic slider)
    if double_pane_h:
        sm = 0.5 * (s0 + s1)
        box_local(mg_trim, sm - 0.018, sm + 0.018, 0.095, 0.120, z0 + 0.044, z1 - 0.044, m_trim)
    else:
        zm = 0.5 * (z0 + z1) + 0.03
        box_local(mg_trim, s0 + 0.044, s1 - 0.044, 0.095, 0.120, zm - 0.020, zm + 0.020, m_trim)

    # 6. Muted burgundy louvered shutters (cleanly clear of exterior casing & siding -> 0 SAT!)
    if shutters:
        m_sh = M["MC_Shutter_Burgundy"]
        for side in (-1, 1):
            if side < 0:
                sa, sb = s0 - 0.098 - shutter_w, s0 - 0.098
            else:
                sa, sb = s1 + 0.098, s1 + 0.098 + shutter_w
            # Outer stiles + top/middle/bottom rails + louvered core panel
            box_local(mg_shutter, sa, sb, -0.042, -0.012, z0 - 0.015, z1 + 0.040, m_sh)
            # Subtle raised louver slats proud on front face (-0.054..-0.044)
            n_slats = max(6, int((z1 - z0) / 0.115))
            dz = (z1 - z0 - 0.12) / n_slats
            for k in range(n_slats):
                sz0 = z0 + 0.06 + k * dz
                box_local(mg_shutter, sa + 0.035, sb - 0.035, -0.052, -0.044, sz0, sz0 + dz * 0.52, m_sh)


def add_exterior_door(mg_trim: MeshGroup, mg_glass: MeshGroup, M, p0, p1, s_center, z0, z1, width, inward_sign):
    """Build glass-top Victorian oak entry door (01_1F_img-8297) cleanly inside cut doorway."""
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    L = math.hypot(dx, dy)
    tx, ty = dx / L, dy / L
    nx, ny = -ty * inward_sign, tx * inward_sign

    def box_local(mg, s_a, s_b, d_a, d_b, za, zb, mat):
        if s_b - s_a < 1e-4 or d_b - d_a < 1e-4 or zb - za < 1e-4:
            return
        si = mg.slot(mat)
        corners = [
            (s_a, d_a, za), (s_b, d_a, za), (s_b, d_b, za), (s_a, d_b, za),
            (s_a, d_a, zb), (s_b, d_a, zb), (s_b, d_b, zb), (s_a, d_b, zb),
        ]
        vs = [
            mg.bm.verts.new((p0[0] + tx * s + nx * d, p0[1] + ty * s + ny * d, z))
            for s, d, z in corners
        ]
        for q in (
            (0, 3, 2, 1), (4, 5, 6, 7),
            (0, 1, 5, 4), (2, 3, 7, 6),
            (1, 2, 6, 5), (3, 0, 4, 7),
        ):
            f = mg.bm.faces.new([vs[k] for k in q])
            f.material_index = si
            for lp in f.loops:
                co = lp.vert.co
                lp[mg.uv].uv = (co.x + co.y, co.z)

    s0, s1 = s_center - width * 0.5, s_center + width * 0.5
    m_oak = M["MC_Oak_Victorian"]
    m_trim = M["MC_Trim_White"]
    m_brass = M["MC_Brass"]

    # Jambs & head liner inside cavity
    box_local(mg_trim, s0 + 0.004, s0 + 0.044, 0.010, 0.268, z0, z1 - 0.004, m_oak)
    box_local(mg_trim, s1 - 0.044, s1 - 0.004, 0.010, 0.268, z0, z1 - 0.004, m_oak)
    box_local(mg_trim, s0 + 0.046, s1 - 0.046, 0.010, 0.268, z1 - 0.044, z1 - 0.004, m_oak)
    # Threshold sill (8 mm clear below doorway cutout bottom z0)
    box_local(mg_trim, s0 + 0.004, s1 - 0.004, -0.025, 0.275, z0 - 0.045, z0 - 0.008, m_oak)
    # Exterior & interior casings
    box_local(mg_trim, s0 - 0.09, s0 - 0.002, -0.034, -0.008, z0, z1 + 0.095, m_trim)
    box_local(mg_trim, s1 + 0.002, s1 + 0.09, -0.034, -0.008, z0, z1 + 0.095, m_trim)
    box_local(mg_trim, s0, s1, -0.034, -0.008, z1 + 0.002, z1 + 0.095, m_trim)
    box_local(mg_trim, s0 - 0.10, s0 + 0.004, 0.272, 0.296, z0, z1 + 0.105, m_oak)
    box_local(mg_trim, s1 - 0.004, s1 + 0.10, 0.272, 0.296, z0, z1 + 0.105, m_oak)
    box_local(mg_trim, s0 + 0.006, s1 - 0.006, 0.272, 0.296, z1 - 0.002, z1 + 0.105, m_oak)

    # Door leaf (wood stiles/lower panel + clear upper vision pane)
    ds0, ds1 = s0 + 0.048, s1 - 0.048
    gz0, gz1 = z0 + 0.96, z1 - 0.18
    # Lower panel, stiles, top rail
    box_local(mg_trim, ds0, ds1, 0.092, 0.140, z0 + 0.004, gz0, m_oak)
    box_local(mg_trim, ds0, ds0 + 0.12, 0.092, 0.140, gz0 + 0.002, gz1, m_oak)
    box_local(mg_trim, ds1 - 0.12, ds1, 0.092, 0.140, gz0 + 0.002, gz1, m_oak)
    box_local(mg_trim, ds0, ds1, 0.092, 0.140, gz1 + 0.002, z1 - 0.048, m_oak)
    # Upper glass lite
    box_local(mg_glass, ds0 + 0.122, ds1 - 0.122, 0.112, 0.118, gz0 + 0.004, gz1 - 0.002, M["MC_Glass_Exterior"])
    # Brass lever/knob on both sides
    box_local(mg_trim, ds1 - 0.095, ds1 - 0.055, 0.055, 0.090, z0 + 0.92, z0 + 0.96, m_brass)
    box_local(mg_trim, ds1 - 0.095, ds1 - 0.055, 0.142, 0.178, z0 + 0.92, z0 + 0.96, m_brass)


# ---------------------------------------------------------------------------
# Cross-Gabled Victorian Roof System (Exact LiDAR 11.10 m Ridge, Zero SAT!)
# ---------------------------------------------------------------------------
def build_roof_and_chimney(mg_roof: MeshGroup, mg_siding: MeshGroup, mg_trim: MeshGroup, mg_glass: MeshGroup, M):
    """Build exact Esri Z20 + 2018 LiDAR cross-gabled Victorian roof & brick chimney."""
    m_sh = M["MC_Roof_Shingle"]
    m_tr = M["MC_Trim_White"]
    m_sd = M["MC_Siding_White"]
    m_fl = M["MC_Flashing_Dark"]
    m_br = M["MC_Chimney_Brick"]
    m_co = M["MC_Concrete"]
    m_nv = M["MC_CAD_Navy"]

    def add_roof_slab(pts_top, thick=0.14, mat_top=m_sh, mat_bot=m_nv, mat_edge=m_tr):
        """Extrude a planar sloped roof polygon downward by `thick` in Z -> watertight, zero coplanar overlaps."""
        n = len(pts_top)
        if n < 3:
            return
        si_t = mg_roof.slot(mat_top)
        si_b = mg_roof.slot(mat_bot)
        si_e = mg_roof.slot(mat_edge)
        vt = [mg_roof.bm.verts.new(p) for p in pts_top]
        vb = [mg_roof.bm.verts.new((p[0], p[1], p[2] - thick)) for p in pts_top]
        ft = mg_roof.bm.faces.new(vt)
        ft.material_index = si_t
        for lp in ft.loops:
            lp[mg_roof.uv].uv = (lp.vert.co.x, lp.vert.co.y)
        fb = mg_roof.bm.faces.new(list(reversed(vb)))
        fb.material_index = si_b
        for lp in fb.loops:
            lp[mg_roof.uv].uv = (lp.vert.co.x, lp.vert.co.y)
        for i in range(n):
            j = (i + 1) % n
            fe = mg_roof.bm.faces.new((vb[i], vb[j], vt[j], vt[i]))
            fe.material_index = si_e
            for lp in fe.loops:
                lp[mg_roof.uv].uv = (lp.vert.co.x + lp.vert.co.y, lp.vert.co.z)

    # Core coordinate lines matching FID 822 + Esri Z20 aerial!
    # Main N-S ridge at X_R = -0.75 (from Y = -4.85 to Y = +9.15)
    # Front E-W ridge at Y_R = -4.85 (from X = -5.92 to X = -0.75, and continuing to East eave X = +4.42)
    X_W, X_R, X_E = -5.92, -0.75, 4.42
    Y_S, Y_R, Y_N = -9.42, -4.85, 9.15
    Z_E = Z_EAVE + 0.08  # top of shingle eave = 7.03
    Z_T = Z_RIDGE        # 11.10 exact LiDAR ridge!

    # Valley intersection slope:
    # N-S roof slopes X from X_R=-0.75 to X_W=-5.92 (dx=5.17) and X_E=+4.42 (dx=5.17):
    #   z_ns(x) = Z_T - (Z_T - Z_E) * abs(x - X_R) / 5.17
    # Front E-W roof slopes Y from Y_R=-4.85 to Y_S=-9.42 (dy=4.57) and Y_R+4.57=-0.28:
    #   z_ew(y) = Z_T - (Z_T - Z_E) * abs(y - Y_R) / 4.57
    # Clean exact valley lines where z_ns == z_ew:
    #   NW valley: (X_R, Y_R, Z_T) -> (X_W, Y_R + 4.57, Z_E) = (-5.92, -0.28, Z_E)
    #   SW slope:  runs straight along South eave from X_W=-5.92 to X_E=+4.42!
    #   NE valley: (X_R, Y_R, Z_T) -> (X_E, Y_R + 4.57, Z_E) = (+4.42, -0.28, Z_E)

    # 1. Main N-S Roof — West Slope (North of NW valley: Y = -0.28..+9.15)
    add_roof_slab([
        (X_W, -0.28, Z_E),
        (X_W, Y_N, Z_E),
        (X_R, Y_N, Z_T),
        (X_R, Y_R, Z_T),
    ])

    # 2. Main N-S Roof — East Slope (North of NE valley: Y = -0.28..+9.15)
    # Split cleanly around East Cross-Gable at Y = -0.28..+3.72? Better: East Cross-Gable ridge at Y=0.10, Z=9.95
    # meets Main East Slope cleanly at X_meet = X_R + 5.17*(Z_T - 9.95)/(Z_T - Z_E) = -0.75 + 1.46 = +0.71
    add_roof_slab([
        (X_R, Y_R, Z_T),
        (X_R, Y_N, Z_T),
        (X_E, Y_N, Z_E),
        (X_E, -0.28, Z_E),
    ])

    # 3. Front E-W Cross-Wing — North Slope (West side: triangle from West Gable to NW valley)
    add_roof_slab([
        (X_W, Y_R, Z_T),
        (X_W, -0.28, Z_E),
        (X_R, Y_R, Z_T),
    ])

    # 4. Front E-W Cross-Wing — South Slope (Facing Wiggins St! Spans X_W..X_E, Y_S..Y_R)
    # Note: SE Projecting Front Cross-Gable (X = +0.35..+4.42) rises out of the East half of this slope.
    # To guarantee ZERO overlapping roof faces, split South slope cleanly around SE Cross-Gable valleys!
    # SE Cross-Gable: ridge X_sg = +2.38, eave X = +0.35..+4.41 (half_w = 2.03), Z_sg_ridge = 9.78
    # At Z = 9.78, Front South slope is at Y_meet = Y_R - 4.57*(Z_T - 9.78)/(Z_T - Z_E) = -4.85 - 1.48 = -6.33
    X_SG0, X_SGR, X_SG1 = 0.35, 2.38, 4.41
    Y_SG_S = -9.85
    Y_SG_MEET = -6.33
    Z_SG_R = 9.78
    # South slope West + Upper polygon (strictly outside the SE cross-gable triangle!)
    add_roof_slab([
        (X_W, Y_S, Z_E),
        (X_W, Y_R, Z_T),
        (X_R, Y_R, Z_T),
        (X_E, -0.28, Z_E),
        (X_E, Y_S, Z_E),
        (X_SG1, Y_S, Z_E),
        (X_SGR, Y_SG_MEET, Z_SG_R),
        (X_SG0, Y_S, Z_E),
    ])

    # 5. SE Projecting Front Cross-Gable Roof (West & East slopes, facing Wiggins St!)
    add_roof_slab([
        (X_SG0, Y_SG_S, Z_E),
        (X_SG0, Y_S, Z_E),
        (X_SGR, Y_SG_MEET, Z_SG_R),
        (X_SGR, Y_SG_S, Z_SG_R),
    ])
    add_roof_slab([
        (X_SGR, Y_SG_S, Z_SG_R),
        (X_SGR, Y_SG_MEET, Z_SG_R),
        (X_SG1, Y_S, Z_E),
        (X_SG1, Y_SG_S, Z_E),
    ])

    # 6. East Mid Cross-Gable Roof over East Bumpout V02..V05 (X = +4.42..+6.72, Y = -3.60..+3.80)
    # Starts cleanly at X = +4.42 (right outside the main East eave -> 0 overlap with main slope!)
    Y_EG0, Y_EGR, Y_EG1 = -3.60, 0.10, 3.80
    X_EG0, X_EG1 = 4.42, 6.72
    Z_EG_R = 9.45
    # Bridge back onto main roof at X = +1.30 (offset +0.02 m cleanly above? No — exact valley start at X_EG0!)
    # Compute exact line where East gable hits Main East slope:
    # At X = 1.12, Z_main = 11.10 - 4.07*(1.87/5.17) = 9.63 -> keep East gable ridge Z_EG_R = 9.45 meeting main slope at X_m = 1.35!
    # Wait: since Main East slope is already continuous over X_R..X_E, make East Bumpout roof a clean
    # hipped/gabled projection starting strictly at X = X_E + 0.015 = 4.435 (with steep ridge tying into wall at Z=8.95)
    # OR split Main East slope cleanly? Let's make the East wing roof start strictly at X = 4.435 -> 6.72 with clean gable face at X=6.72 & flat ledger cap at X=4.435 (zero coplanar intersection with main slope!).
    add_roof_slab([
        (4.435, Y_EG0, Z_E),
        (6.72, Y_EG0, Z_E),
        (6.72, Y_EGR, 8.95),
        (4.435, Y_EGR, 8.95),
    ])
    add_roof_slab([
        (4.435, Y_EGR, 8.95),
        (6.72, Y_EGR, 8.95),
        (6.72, Y_EG1, Z_E),
        (4.435, Y_EG1, Z_E),
    ])
    # East gable triangle siding wall (X = 6.36, facing East!)
    mg_siding.poly([(6.36, -3.26, Z_EAVE), (6.36, 3.45, Z_EAVE), (6.36, Y_EGR, 8.85)], m_sd)
    mg_siding.poly([(6.20, 3.45, Z_EAVE), (6.20, -3.26, Z_EAVE), (6.20, Y_EGR, 8.85)], M["MC_CAD_Navy"])

    # 7. NE Rear Kitchen Wing Shed Roof (cleanly tied to V01=(+5.46, +8.80) & East Bumpout -> ZERO open triangle in ext_07!)
    add_roof_slab([
        (4.435, 3.82, 8.20),
        (5.76, 3.82, Z_E),
        (5.76, 9.12, Z_E),
        (4.435, 9.12, 8.20),
    ])
    # Seal NE shed roof North & South cheeks cleanly
    mg_siding.poly([(4.08, 8.70, Z_EAVE), (5.46, 8.70, Z_EAVE), (4.08, 8.70, 8.20)], m_sd)
    mg_siding.poly([(4.435, 3.84, Z_EAVE), (4.435, 3.84, 8.10), (5.46, 3.84, Z_EAVE)], m_sd)

    # 8. Crisp Gable End Walls (West Front Gable, North Rear Gable, SE Front Cross-Gable w/ 3F Attic Window!)
    # West Front Gable (at X = -5.56, Y = -9.03..-0.28, Z = 6.95..11.00)
    mg_siding.poly([(-5.56, -9.03, Z_EAVE), (-5.56, -0.28, Z_EAVE), (-5.56, Y_R, Z_T - 0.12)], m_sd)
    mg_siding.poly([(-5.42, -0.28, Z_EAVE), (-5.42, -9.03, Z_EAVE), (-5.42, Y_R, Z_T - 0.18)], m_nv)

    # North Rear Gable (strictly clipped under exact N-S roof slope z_ns(x) -> ZERO poke-through above shingles!)
    x_l775 = X_R - 5.17 * (Z_T - 7.75) / (Z_T - Z_E)
    x_r775 = X_R + 5.17 * (Z_T - 7.75) / (Z_T - Z_E)
    x_nl = X_R - 5.17 * (Z_T - 8.55) / (Z_T - Z_E)
    x_nr = X_R + 5.17 * (Z_T - 8.55) / (Z_T - Z_E)
    mg_siding.poly([(-5.54, 8.70, Z_EAVE), (4.08, 8.70, Z_EAVE), (x_r775, 8.70, 7.75), (x_l775, 8.70, 7.75)], m_sd)
    mg_siding.poly([(x_l775, 8.70, 7.75), (-1.30, 8.70, 7.75), (-1.30, 8.70, 8.55), (x_nl, 8.70, 8.55)], m_sd)
    mg_siding.poly([(-0.20, 8.70, 7.75), (x_r775, 8.70, 7.75), (x_nr, 8.70, 8.55), (-0.20, 8.70, 8.55)], m_sd)
    mg_siding.poly([(x_nl, 8.70, 8.55), (x_nr, 8.70, 8.55), (X_R, 8.70, Z_T - 0.14)], m_sd)
    mg_siding.poly([(4.08, 8.545, Z_EAVE), (-5.54, 8.545, Z_EAVE), (x_l775, 8.545, 7.75), (x_r775, 8.545, 7.75)], m_nv)
    mg_siding.poly([(-1.30, 8.545, 7.75), (x_l775, 8.545, 7.75), (x_nl, 8.545, 8.55), (-1.30, 8.545, 8.55)], m_nv)
    mg_siding.poly([(x_r775, 8.545, 7.75), (-0.20, 8.545, 7.75), (-0.20, 8.545, 8.55), (x_nr, 8.545, 8.55)], m_nv)
    mg_siding.poly([(x_nr, 8.545, 8.55), (x_nl, 8.545, 8.55), (X_R, 8.545, Z_T - 0.18)], m_nv)
    mg_trim.box(-5.88, -4.04, -9.40, -8.46, Z_EAVE - 0.08, Z_EAVE - 0.022, m_tr)
    # Attic North window glass & trim
    mg_glass.box(-1.26, -0.24, 8.63, 8.64, 7.79, 8.51, M["MC_Glass_Exterior"])
    mg_trim.box(-1.34, -1.26, 8.56, 8.73, 7.73, 8.59, m_tr)
    mg_trim.box(-0.24, -0.16, 8.56, 8.73, 7.73, 8.59, m_tr)
    mg_trim.box(-1.26, -0.24, 8.56, 8.73, 8.51, 8.59, m_tr)
    mg_trim.box(-1.36, -0.14, 8.56, 8.75, 7.71, 7.79, m_tr)

    # SE Projecting Front Cross-Gable End Wall (strictly clipped under SE gable roof slope -> ZERO poke-through in ext_04!)
    dx_w = 2.03 * (Z_SG_R - 7.90) / (Z_SG_R - Z_E)
    dx_t = 2.03 * (Z_SG_R - 8.52) / (Z_SG_R - Z_E)
    # Lower trapezoid strictly under SE roof slope from Z_EAVE..7.90
    mg_siding.poly([(0.69, -9.48, Z_EAVE), (4.07, -9.48, Z_EAVE), (X_SGR + dx_w, -9.48, 7.90), (X_SGR - dx_w, -9.48, 7.90)], m_sd)
    mg_siding.poly([(X_SGR - dx_w, -9.48, 7.90), (1.83, -9.48, 7.90), (1.83, -9.48, 8.52), (X_SGR - dx_t, -9.48, 8.52)], m_sd)
    mg_siding.poly([(2.93, -9.48, 7.90), (X_SGR + dx_w, -9.48, 7.90), (X_SGR + dx_t, -9.48, 8.52), (2.93, -9.48, 8.52)], m_sd)
    mg_siding.poly([(X_SGR - dx_t, -9.48, 8.52), (X_SGR + dx_t, -9.48, 8.52), (X_SGR, -9.48, Z_SG_R - 0.14)], m_sd)
    # Inner navy CAD gable back
    mg_siding.poly([(4.07, -9.34, Z_EAVE), (0.69, -9.34, Z_EAVE), (X_SGR - dx_w, -9.34, 7.90), (X_SGR + dx_w, -9.34, 7.90)], m_nv)
    mg_siding.poly([(X_SGR + dx_t, -9.34, 8.52), (X_SGR - dx_t, -9.34, 8.52), (X_SGR, -9.34, Z_SG_R - 0.18)], m_nv)
    mg_siding.poly([(1.83, -9.34, 7.90), (X_SGR - dx_w, -9.34, 7.90), (X_SGR - dx_t, -9.34, 8.52), (1.83, -9.34, 8.52)], m_nv)
    mg_siding.poly([(X_SGR + dx_w, -9.34, 7.90), (2.93, -9.34, 7.90), (2.93, -9.34, 8.52), (X_SGR + dx_t, -9.34, 8.52)], m_nv)
    # 3F Front Attic Horizontal 2-Pane Sliding Window (img-6426.jpg)
    mg_glass.box(1.88, 2.88, -9.42, -9.41, 7.95, 8.47, M["MC_Glass_Exterior"])
    mg_trim.box(1.78, 1.872, -9.51, -9.35, 7.938, 8.472, m_tr)
    mg_trim.box(2.888, 2.98, -9.51, -9.35, 7.938, 8.472, m_tr)
    mg_trim.box(1.78, 2.98, -9.52, -9.34, 8.480, 8.58, m_tr)
    mg_trim.box(1.76, 3.00, -9.55, -9.32, 7.83, 7.930, m_tr)
    mg_trim.box(2.36, 2.40, -9.46, -9.43, 7.95, 8.47, m_tr)  # vertical center slider mullion

    # 9. Crisp Ridge Caps (proud +0.025 m above shingle peaks -> zero SAT!)
    mg_roof.box(X_R - 0.12, X_R + 0.12, Y_R - 0.12, Y_N, Z_T + 0.015, Z_T + 0.065, m_fl)
    mg_roof.box(X_W, X_R - 0.125, Y_R - 0.12, Y_R + 0.12, Z_T + 0.015, Z_T + 0.065, m_fl)
    mg_roof.box(X_SGR - 0.10, X_SGR + 0.10, Y_SG_S, Y_SG_MEET, Z_SG_R + 0.015, Z_SG_R + 0.060, m_fl)
    mg_roof.box(4.44, 6.72, Y_EGR - 0.10, Y_EGR + 0.10, 8.965, 9.010, m_fl)

    # 10. Tall Red-Brick Chimney right on Front Ridge Junction (X=-0.75, Y=-4.85, Z=12.15 m!)
    cx, cy = -0.75, -4.85
    mg_roof.box(cx - 0.36, cx + 0.36, cy - 0.40, cy + 0.40, Z_F3_CLG + 0.20, Z_CHIM - 0.14, m_br)
    # Dark step-flashing collar around roof penetration (img-6426.jpg)
    mg_roof.box(cx - 0.42, cx + 0.42, cy - 0.46, cy + 0.46, Z_T - 0.28, Z_T + 0.24, m_fl)
    # Corbeled concrete crown cap + clay flue liner
    mg_roof.box(cx - 0.42, cx + 0.42, cy - 0.46, cy + 0.46, Z_CHIM - 0.135, Z_CHIM - 0.03, m_co)
    mg_roof.box(cx - 0.18, cx + 0.18, cy - 0.20, cy + 0.20, Z_CHIM - 0.025, Z_CHIM + 0.14, m_fl)

    # 11. White Roof Gutters & Downspouts (img-6426.jpg & img-8619.jpg)
    # South eave gutter (West of cross-gable)
    mg_trim.box(X_W - 0.08, X_SG0 - 0.02, Y_S - 0.10, Y_S - 0.01, Z_E - 0.16, Z_E - 0.04, m_tr)
    # West eave gutter
    mg_trim.box(X_W - 0.10, X_W - 0.01, -0.28, Y_N, Z_E - 0.16, Z_E - 0.04, m_tr)
    # East eave gutter (strictly North of East bumpout roof at Y=+3.82 -> zero roof SAT!)
    mg_trim.box(X_E + 0.015, X_E + 0.105, 3.85, Y_N, Z_E - 0.16, Z_E - 0.04, m_tr)
    # Vertical white downspouts at SW corner & NW corner
    mg_trim.box(-5.67, -5.59, -8.56, -8.48, Z_GRADE + 0.12, Z_E - 0.16, m_tr)
    mg_trim.box(-5.67, -5.59, 8.30, 8.38, Z_GRADE + 0.12, Z_E - 0.16, m_tr)


# ---------------------------------------------------------------------------
# SE Covered Entry Porch, West 1F Bay Window, Full-Width Raised Front Deck,
# Swing, Picnic Table, Stone Landscaping Border & 'MACLURE est. 1966' Boulder
# ---------------------------------------------------------------------------
def build_porch_deck_and_site(mg_ext: MeshGroup, mg_deck: MeshGroup, mg_glass: MeshGroup, mg_site: MeshGroup, M):
    m_cd = M["MC_Deck_Cedar"]
    m_dr = M["MC_Deck_DarkRail"]
    m_sh = M["MC_Roof_Shingle"]
    m_tr = M["MC_Trim_White"]
    m_sd = M["MC_Siding_White"]
    m_st = M["MC_Boulder_Stone"]
    m_ed = M["MC_Edging_Stone"]
    m_mu = M["MC_Mulch_Dark"]
    m_gr = M["MC_Grass_Lawn"]
    m_fg = M["MC_Foliage_Green"]
    m_ft = M["MC_Foliage_GrassTan"]
    m_co = M["MC_Concrete"]
    m_fl = M["MC_Flashing_Dark"]

    # 1. SE Covered Entry Porch Canopy (X = +4.08..+6.45, Y = -9.65..-3.28, LiDAR 3.35 m!)
    # Sloped roof: ledger at X=4.10 Z=4.12 down to outer eave at X=6.45 Z=3.36
    si_sh = mg_ext.slot(m_sh)
    si_tr = mg_ext.slot(m_tr)
    # Build cleanly extruded shed roof polygon
    pts_top = [(4.10, -9.75, 4.16), (6.50, -9.75, 3.38), (6.50, -3.28, 3.38), (4.10, -3.28, 4.16)]
    vt = [mg_ext.bm.verts.new(p) for p in pts_top]
    vb = [mg_ext.bm.verts.new((p[0], p[1], p[2] - 0.14)) for p in pts_top]
    f = mg_ext.bm.faces.new(vt); f.material_index = si_sh
    for lp in f.loops: lp[mg_ext.uv].uv = (lp.vert.co.x, lp.vert.co.y)
    f = mg_ext.bm.faces.new(list(reversed(vb))); f.material_index = si_tr
    for i in range(4):
        j = (i + 1) % 4
        fe = mg_ext.bm.faces.new((vb[i], vb[j], vt[j], vt[i]))
        fe.material_index = si_tr
    # Porch ceiling soffit box + solid enclosed South porch gable triangle (img-6426.jpg!)
    mg_ext.box(4.10, 6.40, -9.60, -3.30, 3.16, 3.24, m_tr)
    mg_ext.poly([(4.12, -9.58, 3.245), (6.36, -9.58, 3.245), (4.12, -9.58, 4.00)], m_sd)
    mg_ext.poly([(6.36, -9.48, 3.245), (4.12, -9.48, 3.245), (4.12, -9.48, 4.00)], m_tr)
    # Two dark-stained square porch support posts sitting cleanly on the front deck
    for py in (-9.38, -6.20):
        mg_deck.box(6.02, 6.18, py - 0.08, py + 0.08, Z_DECK + 0.008, 3.155, m_dr)

    # 2. West 1F Dining Bay Window (X = -6.22..-5.60, Y = -2.75..-0.45, matches img-8619 & 02_1F!)
    # Foundation skirt + clapboard walls + 3 windows + hipped mini shingle roof (clean 12 mm separations -> 0 SAT!)
    mg_ext.box(-6.22, -5.60, -2.75, -0.45, Z_GRADE + 0.01, Z_F1 - 0.030, M["MC_Foundation"])
    # Outer white clapboard piers & spandrel below/above windows
    mg_ext.box(-6.22, -5.60, -2.75, -0.45, Z_F1 - 0.018, 1.408, m_sd)
    mg_ext.box(-6.22, -5.60, -2.75, -0.45, 3.22, Z_F1_CLG - 0.014, m_sd)
    # Corner piers of bay
    mg_ext.box(-6.22, -6.06, -2.75, -2.56, 1.490, 3.210, m_tr)
    mg_ext.box(-6.22, -6.06, -0.64, -0.45, 1.490, 3.210, m_tr)
    mg_ext.box(-6.22, -6.06, -1.66, -1.54, 1.490, 3.210, m_tr)  # center mullion
    # Bay window glazing (West paired panes + North/South side panes)
    mg_glass.box(-6.16, -6.15, -2.54, -1.68, 1.50, 3.20, M["MC_Glass_Exterior"])
    mg_glass.box(-6.16, -6.15, -1.52, -0.66, 1.50, 3.20, M["MC_Glass_Exterior"])
    mg_glass.box(-6.05, -5.62, -2.70, -2.69, 1.50, 3.20, M["MC_Glass_Exterior"])
    mg_glass.box(-6.05, -5.62, -0.51, -0.50, 1.50, 3.20, M["MC_Glass_Exterior"])
    # Bay window sill & hipped shingle cap
    mg_ext.box(-6.28, -5.60, -2.80, -0.40, 1.420, 1.482, m_tr)
    mg_ext.box(-6.32, -5.60, -2.86, -0.34, Z_F1_CLG + 0.005, Z_F1_CLG + 0.10, m_tr)
    # Sloped bay roof
    bpts = [(-6.34, -2.88, Z_F1_CLG + 0.11), (-5.58, -2.88, Z_F1_CLG + 0.56), (-5.58, -0.32, Z_F1_CLG + 0.56), (-6.34, -0.32, Z_F1_CLG + 0.11)]
    bvt = [mg_ext.bm.verts.new(p) for p in bpts]
    bvb = [mg_ext.bm.verts.new((p[0], p[1], p[2] - 0.08)) for p in bpts]
    bf = mg_ext.bm.faces.new(bvt); bf.material_index = si_sh
    mg_ext.bm.faces.new(list(reversed(bvb))).material_index = si_tr
    for i in range(4):
        j = (i + 1) % 4
        mg_ext.bm.faces.new((bvb[i], bvb[j], bvt[j], bvt[i])).material_index = si_tr

    # 3. Full-Width Raised Cedar/Mahogany Front Deck (South facade facing Wiggins St, img-6426.jpg!)
    # Main front deck: X = -5.65..+6.28, Y = -11.95..-9.50 (plus East porch extension Y = -9.50..-3.30, X = +4.10..+6.28)
    dx0, dx1 = -5.65, 6.28
    dy0, dy1 = -11.95, -9.50
    mg_deck.box(dx0, dx1, dy0, dy1, Z_DECK - 0.18, Z_DECK, m_cd)
    # SE covered porch deck floor (contiguous extension into the SE recess!)
    mg_deck.box(4.10, dx1, -9.495, -3.30, Z_DECK - 0.18, Z_DECK, m_cd)
    # Rim fascia skirt (stops cleanly at SE stair opening X=4.08 -> 0 SAT!)
    mg_deck.box(dx0 - 0.02, 4.08, dy0 - 0.042, dy0 - 0.010, Z_DECK - 0.22, Z_DECK + 0.005, m_dr)
    # Deck support posts to grade
    for px in (-5.52, -2.60, 0.40, 3.80, 6.14):
        mg_deck.box(px - 0.06, px + 0.06, dy0 + 0.06, dy0 + 0.18, Z_GRADE, Z_DECK - 0.185, m_dr)
    mg_deck.box(6.08, 6.20, -6.26, -6.14, Z_GRADE, Z_DECK - 0.185, m_dr)

    # Diagonal wooden lattice skirting under front & west deck edges (img-6426.jpg & img-6427.jpg)
    # South front edge lattice (left of SE steps: X = -5.58..+3.95)
    lx = -5.50
    while lx < 3.70:
        mg_deck.cyl((lx, dy0 + 0.08, 0.06), (lx + 0.36, dy0 + 0.08, Z_DECK - 0.19), 0.013, m_cd, segs=6)
        mg_deck.cyl((lx + 0.36, dy0 + 0.08, 0.06), (lx, dy0 + 0.08, Z_DECK - 0.19), 0.013, m_cd, segs=6)
        lx += 0.28
    # West deck edge lattice
    ly = dy0 + 0.10
    while ly < -9.70:
        mg_deck.cyl((dx0 + 0.08, ly, 0.06), (dx0 + 0.08, ly + 0.36, Z_DECK - 0.19), 0.013, m_cd, segs=6)
        mg_deck.cyl((dx0 + 0.08, ly + 0.36, 0.06), (dx0 + 0.08, ly, Z_DECK - 0.19), 0.013, m_cd, segs=6)
        ly += 0.28

    # Deck perimeter guardrail — dense vertical balusters + top/bottom rails (img-6426.jpg!)
    # Open stair entrance on SE right side: X = +4.10..+6.10
    rail_z_top = Z_DECK + 0.94
    rail_z_bot = Z_DECK + 0.10
    # South rail (X = -5.58..+4.05; posts 12 mm proud of rails -> 0 SAT!)
    for px in (-5.54, -2.50, 0.60, 4.02):
        mg_deck.box(px - 0.060, px + 0.060, dy0 + 0.018, dy0 + 0.162, Z_DECK + 0.008, rail_z_top + 0.03, m_dr)
    for ra, rb in ((-5.475, -2.565), (-2.435, 0.535), (0.665, 3.955)):
        mg_deck.box(ra, rb, dy0 + 0.040, dy0 + 0.140, rail_z_top - 0.05, rail_z_top, m_cd)
        mg_deck.box(ra, rb, dy0 + 0.050, dy0 + 0.130, rail_z_bot, rail_z_bot + 0.045, m_cd)
    bx = -5.38
    while bx < 3.92:
        if all(abs(bx - px) > 0.08 for px in (-5.54, -2.50, 0.60, 4.02)):
            mg_deck.box(bx - 0.018, bx + 0.018, dy0 + 0.072, dy0 + 0.108, rail_z_bot + 0.048, rail_z_top - 0.054, m_cd)
        bx += 0.135
    # West end rail (X = dx0, Y = dy0..-8.55)
    mg_deck.box(dx0 + 0.03, dx0 + 0.15, dy0 + 0.16, -8.55, rail_z_top - 0.05, rail_z_top, m_cd)
    mg_deck.box(dx0 + 0.05, dx0 + 0.13, dy0 + 0.16, -8.55, rail_z_bot, rail_z_bot + 0.045, m_cd)
    by = dy0 + 0.28
    while by < -8.68:
        mg_deck.box(dx0 + 0.072, dx0 + 0.108, by - 0.018, by + 0.018, rail_z_bot + 0.048, rail_z_top - 0.054, m_cd)
        by += 0.135
    # East porch side rail (X = dx1, Y = -11.95..-3.35)
    mg_deck.box(dx1 - 0.15, dx1 - 0.03, dy0 + 0.04, -3.35, rail_z_top - 0.05, rail_z_top, m_cd)
    mg_deck.box(dx1 - 0.13, dx1 - 0.05, dy0 + 0.04, -3.35, rail_z_bot, rail_z_bot + 0.045, m_cd)
    by = dy0 + 0.22
    while by < -3.48:
        if abs(by - (-9.38)) > 0.12 and abs(by - (-6.20)) > 0.12:
            mg_deck.box(dx1 - 0.108, dx1 - 0.072, by - 0.018, by + 0.018, rail_z_bot + 0.048, rail_z_top - 0.054, m_cd)
        by += 0.135

    # 4. SE Front Wooden Porch Steps (4 risers / 3 open treads matching img-6427.jpg!)
    st_x0, st_x1 = 4.10, 6.14
    for step_i in range(3):
        sz = 0.165 * (step_i + 1)
        sy_front = dy0 - 0.30 * (3 - step_i)
        sy_back = sy_front + 0.29
        mg_deck.box(st_x0, st_x1, sy_front, sy_back, sz - 0.045, sz, m_cd)
        # Step stringer cleats under each tread
        for sx in (st_x0 + 0.15, 0.5 * (st_x0 + st_x1), st_x1 - 0.15):
            mg_deck.box(sx - 0.03, sx + 0.03, sy_front + 0.02, sy_back - 0.02, Z_GRADE, sz - 0.048, m_dr)
    # Sloped stair handrails on both sides + newel posts at bottom of steps
    for sx in (st_x0 - 0.05, st_x1 + 0.05):
        mg_deck.box(sx - 0.05, sx + 0.05, dy0 - 0.96, dy0 - 0.86, Z_GRADE, 0.96, m_dr)
        mg_deck.cyl((sx, dy0 + 0.06, rail_z_top), (sx, dy0 - 0.91, 0.94), 0.040, m_cd, segs=8)
        mg_deck.cyl((sx, dy0 + 0.06, rail_z_bot + 0.10), (sx, dy0 - 0.91, 0.36), 0.024, m_cd, segs=8)

    # 5. Iconic Freestanding A-Frame Wooden Porch Swing (left half of deck, img-6426.jpg!)
    sw_x = -2.25
    sw_y = -10.85
    # Left & right A-frame legs (grounded cleanly on deck surface Z_DECK + 0.005)
    for sx in (sw_x - 1.15, sw_x + 1.15):
        mg_deck.cyl((sx, sw_y - 0.65, Z_DECK + 0.005), (sx, sw_y, Z_DECK + 1.88), 0.045, m_cd, segs=8)
        mg_deck.cyl((sx, sw_y + 0.65, Z_DECK + 0.005), (sx, sw_y, Z_DECK + 1.88), 0.045, m_cd, segs=8)
        mg_deck.box(sx - 0.04, sx + 0.04, sw_y - 0.50, sw_y + 0.50, Z_DECK + 0.52, Z_DECK + 0.60, m_cd)
    # Top crossbar + angled knee braces
    mg_deck.box(sw_x - 1.30, sw_x + 1.30, sw_y - 0.055, sw_y + 0.055, Z_DECK + 1.86, Z_DECK + 1.98, m_cd)
    # Suspended wooden bench seat + slatted backrest + steel chains
    mg_deck.box(sw_x - 0.82, sw_x + 0.82, sw_y - 0.28, sw_y + 0.24, Z_DECK + 0.48, Z_DECK + 0.55, m_cd)
    mg_deck.box(sw_x - 0.82, sw_x + 0.82, sw_y + 0.18, sw_y + 0.25, Z_DECK + 0.555, Z_DECK + 1.06, m_cd)
    for sx in (sw_x - 0.78, sw_x + 0.78):
        mg_deck.box(sx - 0.03, sx + 0.03, sw_y - 0.26, sw_y + 0.22, Z_DECK + 0.72, Z_DECK + 0.77, m_cd)
        mg_deck.cyl((sx, sw_y, Z_DECK + 1.86), (sx, sw_y - 0.18, Z_DECK + 0.77), 0.010, M["MC_Stainless"], segs=6)
        mg_deck.cyl((sx, sw_y, Z_DECK + 1.86), (sx, sw_y + 0.18, Z_DECK + 0.96), 0.010, M["MC_Stainless"], segs=6)

    # 6. Wooden Deck Picnic Table (right-center of deck, img-6426.jpg!)
    pt_x, pt_y = 1.65, -10.80
    mg_deck.box(pt_x - 0.85, pt_x + 0.85, pt_y - 0.38, pt_y + 0.38, Z_DECK + 0.72, Z_DECK + 0.77, m_cd)
    mg_deck.box(pt_x - 0.85, pt_x + 0.85, pt_y - 0.76, pt_y - 0.48, Z_DECK + 0.42, Z_DECK + 0.47, m_cd)
    mg_deck.box(pt_x - 0.85, pt_x + 0.85, pt_y + 0.48, pt_y + 0.76, Z_DECK + 0.42, Z_DECK + 0.47, m_cd)
    for sx in (pt_x - 0.58, pt_x + 0.58):
        mg_deck.cyl((sx, pt_y - 0.52, Z_DECK + 0.005), (sx, pt_y + 0.25, Z_DECK + 0.72), 0.036, m_dr, segs=6)
        mg_deck.cyl((sx, pt_y + 0.52, Z_DECK + 0.005), (sx, pt_y - 0.25, Z_DECK + 0.72), 0.036, m_dr, segs=6)
        mg_deck.box(sx - 0.035, sx + 0.035, pt_y - 0.72, pt_y + 0.72, Z_DECK + 0.36, Z_DECK + 0.415, m_dr)

    # 7. Site Ground Lawn strictly OUTSIDE the house footprint (4 clean strips -> ZERO lawn inside basement!)
    mg_site.box(-7.50, 7.20, -14.20, -9.52, -0.06, Z_GRADE, m_gr)   # South front yard
    mg_site.box(-7.50, 7.20, 8.84, 10.50, -0.06, Z_GRADE, m_gr)     # North rear strip
    mg_site.box(-7.50, -5.60, -9.515, 8.835, -0.06, Z_GRADE, m_gr)  # West Chauncey side yard
    mg_site.box(6.40, 7.20, -9.515, 8.835, -0.06, Z_GRADE, m_gr)    # East narrow yard strip
    # Concrete front entry walkway from SE steps down to Wiggins St sidewalk + Chauncey Ave West sidewalk
    mg_site.box(4.15, 6.05, -14.20, dy0 - 0.90, Z_GRADE + 0.008, Z_GRADE + 0.028, m_co)
    mg_site.box(-7.50, -6.50, -14.20, 10.50, Z_GRADE + 0.008, Z_GRADE + 0.028, m_co)
    # North rear parking apron (5 spots behind house, img-6430.jpg) + grounded concrete rear backdoor stoop & steps!
    mg_site.box(-6.40, 6.80, 8.88, 10.50, Z_GRADE + 0.008, Z_GRADE + 0.024, M["MC_Asphalt"])
    # Concrete rear entry stoop & 3 steps at North kitchen backdoor (X = +1.35..+2.75, Y = +8.70..+10.20)
    mg_site.box(1.35, 2.75, 8.70, 9.65, Z_GRADE + 0.028, Z_F1 - 0.06, m_co)
    mg_site.box(1.45, 2.65, 9.655, 9.95, Z_GRADE + 0.028, 0.46, m_co)
    mg_site.box(1.45, 2.65, 9.955, 10.25, Z_GRADE + 0.028, 0.24, m_co)
    mg_deck.cyl((1.40, 8.78, Z_F1 + 0.85), (1.40, 10.18, 0.96), 0.024, M["MC_Iron_Black"], segs=8)
    mg_deck.cyl((2.70, 8.78, Z_F1 + 0.85), (2.70, 10.18, 0.96), 0.024, M["MC_Iron_Black"], segs=8)
    for sx in (1.40, 2.70):
        mg_deck.cyl((sx, 8.78, Z_F1 - 0.06), (sx, 8.78, Z_F1 + 0.85), 0.020, M["MC_Iron_Black"], segs=8)
        mg_deck.cyl((sx, 10.18, 0.24), (sx, 10.18, 0.96), 0.020, M["MC_Iron_Black"], segs=8)

    # 8. Curved Stacked-Stone Landscape Border & Dark Mulch Bed (strictly separated -> 0 SAT!)
    # Dark mulch bed strictly inside edging blocks (-6.27..+3.84, -13.09..dy0+0.05)
    mg_site.box(-6.26, 3.84, -13.08, dy0 + 0.05, Z_GRADE + 0.008, Z_GRADE + 0.075, m_mu)
    mg_site.box(-6.26, -5.61, dy0 + 0.06, -3.10, Z_GRADE + 0.008, Z_GRADE + 0.075, m_mu)
    # Stacked split-face landscape edging blocks strictly outside mulch bed (2 courses high!)
    ex = -6.30
    while ex < 3.85:
        mg_site.box(ex, ex + 0.23, -13.28, -13.10, Z_GRADE + 0.008, Z_GRADE + 0.11, m_ed)
        mg_site.box(ex + 0.04, ex + 0.25, -13.27, -13.11, Z_GRADE + 0.118, Z_GRADE + 0.21, m_ed)
        ex += 0.255
    ey = -13.05
    while ey < -3.20:
        mg_site.box(-6.46, -6.28, ey, ey + 0.23, Z_GRADE + 0.008, Z_GRADE + 0.11, m_ed)
        mg_site.box(-6.45, -6.29, ey + 0.04, ey + 0.25, Z_GRADE + 0.118, Z_GRADE + 0.21, m_ed)
        ey += 0.255

    # 9. Sculpted 'MACLURE est. 1966' Garden Boulder + Landscape Uplight right beside SE steps (img-6427.jpg!)
    # Sculpted craggy angular limestone boulder + zero-shadow chiseled lettering!
    bx, by = 3.18, -12.68
    mg_site.ico((bx, by + 0.08, 0.44), (0.72, 0.34, 0.48), m_st, subdiv=3, smooth=False, seed=7)
    mg_site.ico((bx - 0.30, by + 0.14, 0.34), (0.44, 0.28, 0.34), m_st, subdiv=2, smooth=False, seed=11)
    # Crisp transparent-alpha RGBA carved lettering quad (shadow-free so letters look truly carved into stone!)
    mg_site.quad(
        (bx - 0.46, by - 0.30, 0.24),
        (bx + 0.46, by - 0.30, 0.24),
        (bx + 0.46, by - 0.30, 0.70),
        (bx - 0.46, by - 0.30, 0.70),
        M["MC_Tex_BoulderSign"],
    )
    # Dark-green metal landscape uplight fixture in front of the boulder (img-6427.jpg!)
    mg_site.box(bx - 0.36, bx - 0.24, by - 0.56, by - 0.48, Z_GRADE + 0.075, 0.22, M["MC_Radiator_Green"])
    mg_site.box_rot((bx - 0.30, by - 0.52, 0.28), (0.16, 0.12, 0.11), (0.35, 0.0, 0.0), m_fl)

    # 10. Naturalized Ornamental Fountain Grasses, Spring Tulips & Lush SW Flowering Pink Hibiscus (img-8619.jpg!)
    # Dense fountain grass clumps along the South front bed
    for gi, gx in enumerate((-4.5, -3.2, -1.8, -0.4, 0.9, 2.0)):
        gy = -12.55 + 0.10 * math.sin(gi * 2.1)
        for bi in range(22):
            ang = bi * (2.0 * math.pi / 22.0) + gi * 0.4
            h = 0.55 + 0.32 * abs(math.sin(bi * 1.7 + gi))
            r_out = 0.22 + 0.18 * abs(math.cos(bi * 2.3))
            mat_b = m_fg if bi % 3 != 0 else m_ft
            mg_site.cyl(
                (gx + 0.05 * math.cos(ang), gy + 0.05 * math.sin(ang), 0.07),
                (gx + r_out * math.cos(ang), gy + r_out * math.sin(ang), h),
                0.016, mat_b, segs=5, r_top=0.004,
            )
    # SW Corner Lush Multi-Branch Flowering Pink Hibiscus Bush (organic arched leafy stems + blossoms, ZERO lollipop balls!)
    hx, hy = -5.85, -12.25
    for si in range(28):
        ang = si * 2.39996  # golden angle natural phyllotaxis!
        rad = 0.18 + 0.48 * ((si % 7) / 6.0)
        h_stem = 0.55 + 1.15 * (0.5 + 0.5 * math.sin(si * 1.3))
        tx, ty, tz = hx + rad * math.cos(ang), hy + rad * math.sin(ang), h_stem
        mg_site.cyl((hx + 0.08 * math.cos(ang), hy + 0.08 * math.sin(ang), 0.07), (tx, ty, tz), 0.014, m_dr, segs=5, r_top=0.006)
        # Cluster of thin flat angled oval leaves along upper branch
        for li in range(4):
            t_f = 0.55 + 0.15 * li
            lx = hx + (tx - hx) * t_f + 0.08 * math.cos(ang + li * 1.5)
            ly = hy + (ty - hy) * t_f + 0.08 * math.sin(ang + li * 1.5)
            lz = 0.07 + (tz - 0.07) * t_f
            mg_site.box_rot((lx, ly, lz), (0.16, 0.09, 0.012), (0.35 * math.sin(li), 0.30 * math.cos(ang), ang + li * 0.9), m_fg)
        if si % 2 == 0:
            mg_site.box_rot((tx, ty, tz + 0.03), (0.09, 0.09, 0.025), (0.4, 0.2, ang), M["MC_Flower_Pink"])
    # Spring tulips & daffodils along SW & boulder garden bed (img-6426.jpg, 12_1.jpg)
    for ti, (tx, ty) in enumerate(((-5.95, -10.8), (-5.95, -9.2), (-5.95, -7.4), (-5.1, -12.75), (2.45, -12.82), (3.85, -12.75))):
        mg_site.ico((tx, ty, 0.14), (0.18, 0.18, 0.10), m_fg, subdiv=1, smooth=True, seed=40 + ti)
        col_f = M["MC_Flower_Tulip"] if ti % 2 == 0 else M["MC_Flower_Yellow"]
        for k in range(3):
            ox, oy = 0.09 * math.cos(k * 2.1), 0.09 * math.sin(k * 2.1)
            mg_site.cyl((tx + ox, ty + oy, 0.12), (tx + ox, ty + oy, 0.34), 0.008, m_fg, segs=5)
            mg_site.ico((tx + ox, ty + oy, 0.37), (0.038, 0.038, 0.052), col_f, subdiv=1, smooth=True, seed=k)


# ---------------------------------------------------------------------------
# Interior Architectural Helpers (Partitions, Cased Doorways, Baseboards,
# Ceiling Luminaires, Radiators, 5-Star Swivel Chairs, Tailored Sofas & Beds)
# ---------------------------------------------------------------------------
def add_partition(mg: MeshGroup, x0, x1, y0, y1, z0, z1, mat_a, mat_b=None, door=None, trim_mat=None, bb_mat=None):
    """Build an axis-aligned interior partition with optional cased doorway & baseboards.

    door: (pos_center, width, h_top, ajar_deg) along the long axis.
    """
    is_x = (x1 - x0) >= (y1 - y0)
    m_b = mat_a if mat_b is None else mat_b
    m_tr = trim_mat
    m_bb = bb_mat

    def wall_piece(xa, xb, ya, yb, za, zb):
        if xb - xa < 1e-4 or yb - ya < 1e-4 or zb - za < 1e-4:
            return
        if mat_a == m_b:
            mg.box(xa, xb, ya, yb, za, zb, mat_a)
        else:
            if is_x:
                ym = 0.5 * (ya + yb)
                mg.box(xa, xb, ya, ym - 0.002, za, zb, mat_a)
                mg.box(xa, xb, ym + 0.002, yb, za, zb, m_b)
            else:
                xm = 0.5 * (xa + xb)
                mg.box(xa, xm - 0.002, ya, yb, za, zb, mat_a)
                mg.box(xm + 0.002, xb, ya, yb, za, zb, m_b)

    def bb_span(a, b):
        if m_bb is None or b - a < 0.18:
            return
        a_, b_ = a + 0.085, b - 0.085
        if b_ - a_ < 0.04:
            return
        if is_x:
            mg.box(a_, b_, y0 - 0.020, y0 - 0.008, z0 + 0.020, z0 + 0.15, m_bb)
            mg.box(a_, b_, y1 + 0.008, y1 + 0.020, z0 + 0.020, z0 + 0.15, m_bb)
        else:
            mg.box(x0 - 0.020, x0 - 0.008, a_, b_, z0 + 0.020, z0 + 0.15, m_bb)
            mg.box(x1 + 0.008, x1 + 0.020, a_, b_, z0 + 0.020, z0 + 0.15, m_bb)

    if door is None:
        wall_piece(x0, x1, y0, y1, z0, z1)
        bb_span(x0 + 0.02 if is_x else y0 + 0.02, x1 - 0.02 if is_x else y1 - 0.02)
        return

    dc, dw, dh, ajar = door
    d0, d1 = dc - dw * 0.5, dc + dw * 0.5
    dt = z0 + dh
    if is_x:
        wall_piece(x0, d0, y0, y1, z0, z1)
        wall_piece(d1, x1, y0, y1, z0, z1)
        wall_piece(d0, d1, y0, y1, dt, z1)
        bb_span(x0 + 0.02, d0 - 0.09)
        bb_span(d1 + 0.09, x1 - 0.02)
        if m_tr:
            # Jambs, header & casings on both faces (offset 4 mm clear of wall)
            mg.box(d0 + 0.002, d0 + 0.036, y0 - 0.002, y1 + 0.002, z0, dt - 0.002, m_tr)
            mg.box(d1 - 0.036, d1 - 0.002, y0 - 0.002, y1 + 0.002, z0, dt - 0.002, m_tr)
            mg.box(d0 + 0.038, d1 - 0.038, y0 - 0.002, y1 + 0.002, dt - 0.036, dt - 0.002, m_tr)
            for yf0, yf1 in ((y0 - 0.022, y0 - 0.004), (y1 + 0.004, y1 + 0.022)):
                mg.box(d0 - 0.085, d0 + 0.002, yf0, yf1, z0, dt + 0.095, m_tr)
                mg.box(d1 - 0.002, d1 + 0.085, yf0, yf1, z0, dt + 0.095, m_tr)
                mg.box(d0 + 0.004, d1 - 0.004, yf0, yf1, dt + 0.002, dt + 0.095, m_tr)
            if ajar != 0:
                # Swung paneled interior door leaf (25 mm floor undercut clears tile overlays -> 0 SAT!)
                ang = math.radians(ajar)
                lw = dw - 0.08
                cx = d0 + 0.04 + 0.5 * lw * math.cos(ang)
                cy = 0.5 * (y0 + y1) + 0.5 * lw * math.sin(ang)
                mg.box_rot((cx, cy, z0 + 0.026 + (dh - 0.06) * 0.5), (lw, 0.042, dh - 0.07), (0.0, 0.0, ang), m_tr)
    else:
        wall_piece(x0, x1, y0, d0, z0, z1)
        wall_piece(x0, x1, d1, y1, z0, z1)
        wall_piece(x0, x1, d0, d1, dt, z1)
        bb_span(y0 + 0.02, d0 - 0.09)
        bb_span(d1 + 0.09, y1 - 0.02)
        if m_tr:
            mg.box(x0 - 0.002, x1 + 0.002, d0 + 0.002, d0 + 0.036, z0, dt - 0.002, m_tr)
            mg.box(x0 - 0.002, x1 + 0.002, d1 - 0.036, d1 - 0.002, z0, dt - 0.002, m_tr)
            mg.box(x0 - 0.002, x1 + 0.002, d0 + 0.038, d1 - 0.038, dt - 0.036, dt - 0.002, m_tr)
            for xf0, xf1 in ((x0 - 0.022, x0 - 0.004), (x1 + 0.004, x1 + 0.022)):
                mg.box(xf0, xf1, d0 - 0.085, d0 + 0.002, z0, dt + 0.095, m_tr)
                mg.box(xf0, xf1, d1 - 0.002, d1 + 0.085, z0, dt + 0.095, m_tr)
                mg.box(xf0, xf1, d0 + 0.004, d1 - 0.004, dt + 0.002, dt + 0.095, m_tr)
            if ajar != 0:
                ang = math.radians(ajar)
                lw = dw - 0.08
                cx = 0.5 * (x0 + x1) - 0.5 * lw * math.sin(ang)
                cy = d0 + 0.04 + 0.5 * lw * math.cos(ang)
                mg.box_rot((cx, cy, z0 + 0.026 + (dh - 0.06) * 0.5), (0.042, lw, dh - 0.07), (0.0, 0.0, ang), m_tr)


def add_ceiling_fan(mg: MeshGroup, M, x, y, z_clg):
    """Victorian brass 5-blade ceiling fan with frosted glass bowl light (04_1F, 09_1F, 22_2F)."""
    mg.cyl((x, y, z_clg - 0.01), (x, y, z_clg - 0.06), 0.09, M["MC_Brass"], segs=12)
    mg.cyl((x, y, z_clg - 0.06), (x, y, z_clg - 0.22), 0.018, M["MC_Brass"], segs=8)
    mg.cyl((x, y, z_clg - 0.20), (x, y, z_clg - 0.30), 0.14, M["MC_Brass"], segs=14)
    mg.cyl((x, y, z_clg - 0.30), (x, y, z_clg - 0.42), 0.14, M["MC_Fixture_Glow"], segs=14, r_top=0.06)
    for i in range(5):
        a = i * (2.0 * math.pi / 5.0)
        bx = x + 0.36 * math.cos(a)
        by = y + 0.36 * math.sin(a)
        mg.box_rot((bx, by, z_clg - 0.24), (0.48, 0.12, 0.014), (0.0, 0.0, a), M["MC_Oak_Victorian"])


def add_dome_light(mg: MeshGroup, M, x, y, z_clg, radius=0.17):
    mg.cyl((x, y, z_clg - 0.008), (x, y, z_clg - 0.045), radius, M["MC_Brass"], segs=16)
    mg.cyl((x, y, z_clg - 0.045), (x, y, z_clg - 0.13), radius * 0.88, M["MC_Fixture_Glow"], segs=16, r_top=radius * 0.45)


def add_linear_fixture(mg: MeshGroup, M, x, y, z_clg, length=1.20, along_x=True):
    if along_x:
        mg.box(x - length * 0.5, x + length * 0.5, y - 0.10, y + 0.10, z_clg - 0.045, z_clg - 0.008, M["MC_Trim_White"])
        mg.box(x - length * 0.46, x + length * 0.46, y - 0.075, y + 0.075, z_clg - 0.072, z_clg - 0.048, M["MC_Fixture_Glow"])
    else:
        mg.box(x - 0.10, x + 0.10, y - length * 0.5, y + length * 0.5, z_clg - 0.045, z_clg - 0.008, M["MC_Trim_White"])
        mg.box(x - 0.075, x + 0.075, y - length * 0.46, y + length * 0.46, z_clg - 0.072, z_clg - 0.048, M["MC_Fixture_Glow"])


def add_recessed_can(mg: MeshGroup, M, x, y, z_clg):
    mg.cyl((x, y, z_clg - 0.006), (x, y, z_clg - 0.022), 0.10, M["MC_Trim_White"], segs=14)
    mg.cyl((x, y, z_clg - 0.022), (x, y, z_clg - 0.032), 0.075, M["MC_Fixture_Glow"], segs=14)


def add_radiator(mg: MeshGroup, M, x, y, z0, length=0.95, along_x=True, green=False):
    mat = M["MC_Radiator_Green"] if green else M["MC_Radiator_White"]
    n_fins = max(6, int(length / 0.072))
    step = length / n_fins
    for i in range(n_fins):
        p = -length * 0.5 + (i + 0.5) * step
        if along_x:
            mg.box(x + p - 0.022, x + p + 0.022, y - 0.09, y + 0.09, z0 + 0.04, z0 + 0.78, mat)
        else:
            mg.box(x - 0.09, x + 0.09, y + p - 0.022, y + p + 0.022, z0 + 0.04, z0 + 0.78, mat)
    # Horizontal top/bottom manifold tie-rods & grounded feet
    if along_x:
        mg.cyl((x - length * 0.48, y, z0 + 0.12), (x + length * 0.48, y, z0 + 0.12), 0.028, mat, segs=8)
        mg.cyl((x - length * 0.48, y, z0 + 0.70), (x + length * 0.48, y, z0 + 0.70), 0.028, mat, segs=8)
        for sx in (-length * 0.42, length * 0.42):
            mg.box(x + sx - 0.02, x + sx + 0.02, y - 0.08, y + 0.08, z0 + 0.004, z0 + 0.04, mat)
    else:
        mg.cyl((x, y - length * 0.48, z0 + 0.12), (x, y + length * 0.48, z0 + 0.12), 0.028, mat, segs=8)
        mg.cyl((x, y - length * 0.48, z0 + 0.70), (x, y + length * 0.48, z0 + 0.70), 0.028, mat, segs=8)
        for sy in (-length * 0.42, length * 0.42):
            mg.box(x - 0.08, x + 0.08, y + sy - 0.02, y + sy + 0.02, z0 + 0.004, z0 + 0.04, mat)


def add_swivel_chair(mg: MeshGroup, M, x, y, z0, yaw_deg=0.0, seat_mat=None):
    """True 5-star caster swivel office/study chair (grounded cleanly on floor)."""
    m_met = M["MC_Stainless"]
    m_bk = M["MC_Iron_Black"]
    m_up = seat_mat or M["MC_Fabric_Navy"]
    yaw = math.radians(yaw_deg)
    # 5 radial legs + 5 casters
    for i in range(5):
        a = yaw + i * (2.0 * math.pi / 5.0)
        lx, ly = x + 0.27 * math.cos(a), y + 0.27 * math.sin(a)
        mg.cyl((x, y, z0 + 0.10), (lx, ly, z0 + 0.06), 0.016, m_met, segs=6)
        mg.cyl((lx, ly, z0 + 0.006), (lx, ly, z0 + 0.056), 0.022, m_bk, segs=8)
    # Gas lift column
    mg.cyl((x, y, z0 + 0.10), (x, y, z0 + 0.44), 0.026, m_bk, segs=8)
    # Contoured seat & backrest
    mg.box_rot((x, y, z0 + 0.465), (0.46, 0.44, 0.065), (0.0, 0.0, yaw), m_up)
    bx = x - 0.20 * math.cos(yaw)
    by = y - 0.20 * math.sin(yaw)
    mg.box_rot((bx, by, z0 + 0.72), (0.06, 0.43, 0.42), (0.0, 0.0, yaw), m_up)
    # Armrests
    for s in (-1, 1):
        ax = x - 0.23 * math.sin(yaw) * s
        ay = y + 0.23 * math.cos(yaw) * s
        mg.box_rot((ax, ay, z0 + 0.62), (0.30, 0.04, 0.03), (0.0, 0.0, yaw), m_bk)
        mg.cyl((ax, ay, z0 + 0.48), (ax, ay, z0 + 0.61), 0.014, m_bk, segs=6)


def add_dining_chair(mg: MeshGroup, M, x, y, z0, yaw_deg=0.0, frame_mat=None, seat_mat=None):
    m_fr = frame_mat or M["MC_Cabinet_White"]
    m_st = seat_mat or M["MC_Fabric_Beige"]
    yaw = math.radians(yaw_deg)
    c, s = math.cos(yaw), math.sin(yaw)
    for dx in (-0.19, 0.19):
        for dy in (-0.19, 0.19):
            px, py = x + dx * c - dy * s, y + dx * s + dy * c
            h_top = 0.90 if dx < 0 else 0.45
            mg.cyl((px, py, z0 + 0.005), (px, py, z0 + h_top), 0.020, m_fr, segs=8)
    mg.box_rot((x, y, z0 + 0.465), (0.44, 0.44, 0.055), (0.0, 0.0, yaw), m_st)
    bx, by = x - 0.19 * c, y - 0.19 * s
    mg.box_rot((bx, by, z0 + 0.74), (0.045, 0.40, 0.34), (0.0, 0.0, yaw), m_fr)


def add_sofa(mg: MeshGroup, M, x, y, z0, length=2.10, depth=0.88, yaw_deg=0.0, mat=None, pillow_mat=None):
    """Tailored upholstered sofa with separated legs, recessed base, 3 seat cushions, 3 back cushions & throw pillows."""
    m_up = mat or M["MC_Fabric_Beige"]
    m_pl = pillow_mat or M["MC_Fabric_Blush"]
    m_wd = M["MC_Walnut_Dark"]
    yaw = math.radians(yaw_deg)
    c, s = math.cos(yaw), math.sin(yaw)

    def loc(lx, ly, lz):
        return (x + lx * c - ly * s, y + lx * s + ly * c, z0 + lz)

    # 4 tapered wooden feet
    for sx in (-length * 0.44, length * 0.44):
        for sy in (-depth * 0.38, depth * 0.38):
            p0 = loc(sx, sy, 0.005)
            p1 = loc(sx, sy, 0.12)
            mg.cyl(p0, p1, 0.028, m_wd, segs=8)
    # Lower deck frame
    mg.box_rot(loc(0, 0, 0.21), (length, depth, 0.17), (0, 0, yaw), m_up)
    # Left & right tailored rolled/tapered arms
    for side in (-1, 1):
        mg.box_rot(loc(side * (length * 0.5 - 0.09), 0, 0.47), (0.17, depth, 0.34), (0, 0, yaw), m_up)
    # Backrest frame
    mg.box_rot(loc(0, -depth * 0.5 + 0.11, 0.56), (length - 0.36, 0.20, 0.54), (0, 0, yaw), m_up)
    # 3 distinct seat cushions (separated by 12 mm gaps so they read plush & crisp!)
    cw = (length - 0.42) / 3.0
    for i in range(3):
        cx = -length * 0.5 + 0.21 + (i + 0.5) * cw
        mg.box_rot(loc(cx, 0.07, 0.37), (cw - 0.016, depth - 0.24, 0.135), (0, 0, yaw), m_up)
        mg.box_rot(loc(cx, -depth * 0.5 + 0.25, 0.62), (cw - 0.020, 0.15, 0.34), (0.14, 0, yaw), m_up)
    # Two contrasting throw pillows
    for side in (-1, 1):
        mg.box_rot(loc(side * (length * 0.34), -0.10, 0.56), (0.34, 0.12, 0.32), (0.20, 0, yaw + side * 0.25), m_pl)


def add_desk(mg: MeshGroup, M, x, y, z0, w=1.22, d=0.62, yaw_deg=0.0, desk_mat=None, add_laptop=True):
    """Articulated student/office desk with twin drawer pedestals, chrome pulls, modesty panel & laptop."""
    m_dk = desk_mat or M["MC_Cabinet_White"]
    m_pl = M["MC_Stainless"]
    yaw = math.radians(yaw_deg)
    c, s = math.cos(yaw), math.sin(yaw)

    def loc(lx, ly, lz):
        return (x + lx * c - ly * s, y + lx * s + ly * c, z0 + lz)

    # Desktop
    mg.box_rot(loc(0, 0, 0.74), (w, d, 0.042), (0, 0, yaw), m_dk)
    # Left pedestal (3 drawers) & right leg panel
    pw = 0.36
    mg.box_rot(loc(-w * 0.5 + pw * 0.5 + 0.02, 0, 0.36), (pw, d - 0.04, 0.71), (0, 0, yaw), m_dk)
    for k in range(3):
        dz = 0.15 + k * 0.21
        mg.box_rot(loc(-w * 0.5 + pw * 0.5 + 0.02, d * 0.5 - 0.008, dz), (pw - 0.04, 0.018, 0.18), (0, 0, yaw), m_dk)
        mg.box_rot(loc(-w * 0.5 + pw * 0.5 + 0.02, d * 0.5 + 0.010, dz), (0.10, 0.016, 0.016), (0, 0, yaw), m_pl)
    mg.box_rot(loc(w * 0.5 - 0.03, 0, 0.36), (0.045, d - 0.04, 0.71), (0, 0, yaw), m_dk)
    # Recessed back modesty panel
    mg.box_rot(loc(0.16, -d * 0.5 + 0.06, 0.48), (w - pw - 0.08, 0.025, 0.46), (0, 0, yaw), m_dk)
    if add_laptop:
        mg.box_rot(loc(0.14, 0.02, 0.772), (0.34, 0.23, 0.014), (0, 0, yaw), m_pl)
        mg.box_rot(loc(0.14, -0.10, 0.875), (0.34, 0.012, 0.21), (-0.20, 0, yaw), M["MC_Screen_Black"])


def add_bed(mg: MeshGroup, M, x, y, z0, w=1.02, length=2.02, yaw_deg=0.0, quilt_mat=None, frame_mat=None, is_bunk=False):
    """Grounded wood/iron bed or double bunk bed with slatted headboard, mattress, draped quilt & pillows."""
    m_fr = frame_mat or M["MC_Oak_Victorian"]
    m_qt = quilt_mat or M["MC_Fabric_Navy"]
    m_sh = M["MC_Cabinet_White"]
    yaw = math.radians(yaw_deg)
    c, s = math.cos(yaw), math.sin(yaw)

    def loc(lx, ly, lz):
        return (x + lx * c - ly * s, y + lx * s + ly * c, z0 + lz)

    post_h = 1.88 if is_bunk else 1.02
    for sx in (-w * 0.5 + 0.035, w * 0.5 - 0.035):
        for sy in (-length * 0.5 + 0.035, length * 0.5 - 0.035):
            h_cur = post_h if (is_bunk or sy < 0) else 0.68
            mg.box_rot(loc(sx, sy, h_cur * 0.5 + 0.004), (0.06, 0.06, h_cur), (0, 0, yaw), m_fr)

    levels = (0.34, 1.32) if is_bunk else (0.34,)
    for lz in levels:
        mg.box_rot(loc(0, 0, lz), (w - 0.04, length - 0.04, 0.09), (0, 0, yaw), m_fr)
        mg.box_rot(loc(0, 0, lz + 0.135), (w - 0.08, length - 0.08, 0.16), (0, 0, yaw), m_sh)
        mg.box_rot(loc(0, 0.18, lz + 0.245), (w - 0.04, length - 0.46, 0.042), (0, 0, yaw), m_qt)
        # Pillows
        mg.box_rot(loc(0, -length * 0.5 + 0.30, lz + 0.295), (w * 0.72, 0.38, 0.11), (0, 0, yaw), m_sh)
        # Headboard horizontal rails
        mg.box_rot(loc(0, -length * 0.5 + 0.035, lz + 0.42), (w - 0.10, 0.03, 0.34), (0, 0, yaw), m_fr)
    if is_bunk:
        # Side ladder & upper safety rail
        mg.box_rot(loc(w * 0.5 - 0.035, 0.0, 1.68), (0.035, length - 0.40, 0.06), (0, 0, yaw), m_fr)
        for rz in (0.45, 0.78, 1.11, 1.44):
            mg.box_rot(loc(w * 0.5 + 0.015, length * 0.30, rz), (0.03, 0.34, 0.035), (0, 0, yaw), m_fr)


def add_toilet(mg: MeshGroup, M, x, y, z0, yaw_deg=0.0):
    m_p = M["MC_Porcelain"]
    m_ch = M["MC_Stainless"]
    yaw = math.radians(yaw_deg)
    c, s = math.cos(yaw), math.sin(yaw)

    def loc(lx, ly, lz):
        return (x + lx * c - ly * s, y + lx * s + ly * c, z0 + lz)

    # Tank
    mg.box_rot(loc(0, -0.22, 0.62), (0.42, 0.18, 0.42), (0, 0, yaw), m_p)
    mg.box_rot(loc(0, -0.22, 0.84), (0.45, 0.21, 0.035), (0, 0, yaw), m_p)
    # Pedestal & sculpted bowl (16-seg cone + rim)
    mg.cyl(loc(0, 0.04, 0.005), loc(0, 0.04, 0.38), 0.12, m_p, segs=16, r_top=0.18)
    mg.cyl(loc(0, 0.08, 0.38), loc(0, 0.08, 0.43), 0.19, m_p, segs=16, r_top=0.19)
    mg.box_rot(loc(0.16, -0.14, 0.76), (0.08, 0.02, 0.02), (0, 0, yaw), m_ch)


def add_hollow_sink(mg: MeshGroup, M, x, y, z0, w=0.58, d=0.46, yaw_deg=0.0, pedestal=False):
    """True 3D hollow recessed porcelain basin with curved gooseneck faucet."""
    m_p = M["MC_Porcelain"]
    m_ch = M["MC_Stainless"]
    yaw = math.radians(yaw_deg)
    c, s = math.cos(yaw), math.sin(yaw)

    def loc(lx, ly, lz):
        return (x + lx * c - ly * s, y + lx * s + ly * c, z0 + lz)

    if pedestal:
        mg.cyl(loc(0, 0, 0.005), loc(0, 0, 0.76), 0.11, m_p, segs=14, r_top=0.085)
    # 4-sided rim leaving a real hollow center basin!
    rim_z = 0.82
    mg.box_rot(loc(0, -d * 0.5 + 0.05, rim_z), (w, 0.10, 0.12), (0, 0, yaw), m_p)
    mg.box_rot(loc(0, d * 0.5 - 0.04, rim_z), (w, 0.08, 0.12), (0, 0, yaw), m_p)
    mg.box_rot(loc(-w * 0.5 + 0.04, 0.0, rim_z), (0.08, d - 0.18, 0.12), (0, 0, yaw), m_p)
    mg.box_rot(loc(w * 0.5 - 0.04, 0.0, rim_z), (0.08, d - 0.18, 0.12), (0, 0, yaw), m_p)
    # Basin bottom plate below rim
    mg.box_rot(loc(0, 0.0, rim_z - 0.065), (w - 0.14, d - 0.16, 0.025), (0, 0, yaw), m_p)
    # Chrome faucet neck & spout
    mg.cyl(loc(0, -d * 0.5 + 0.06, rim_z + 0.06), loc(0, -d * 0.5 + 0.06, rim_z + 0.22), 0.015, m_ch, segs=8)
    mg.cyl(loc(0, -d * 0.5 + 0.06, rim_z + 0.22), loc(0, -d * 0.5 + 0.18, rim_z + 0.19), 0.013, m_ch, segs=8)


# ---------------------------------------------------------------------------
# Floor Slab Builder With Clean Stairwell Cutout (Exact Inside FID 822!)
# ---------------------------------------------------------------------------
def add_floor_with_cutout(mg: MeshGroup, z0, z1, mat_top, mat_bot, hole=None, include_east_wing=True, include_se_bay=True):
    """Build exact non-overlapping interior floor strips strictly inside FID 822 inner wall face.

    FID 822 inner wall bounds (inward 0.275 m):
      Main West/Central bar: X = -5.27..+3.78, Y = -8.17..+8.11 (with SW front bay X = -3.80..+0.40, Y = -8.75..-8.17
                                                                and SE front bay X = +0.72..+3.78, Y = -9.18..-8.17)
      East mid bumpout:      X = +3.785..+6.08, Y = -2.98..+3.17
      NE kitchen rear wing:  X = +3.785..+5.17, Y = +3.175..+8.52
    """
    rects = []
    # Main West-to-Center bar (-5.27..+3.78, -8.17..+8.11), split around optional stairwell hole
    mx0, mx1, my0, my1 = -5.27, 3.78, -8.17, 8.11
    if hole is None:
        rects.append((mx0, mx1, my0, my1))
    else:
        hx0, hx1, hy0, hy1 = hole
        rects.append((mx0, hx0 - 0.004, my0, my1))
        rects.append((hx1 + 0.004, mx1, my0, my1))
        rects.append((hx0 - 0.002, hx1 + 0.002, my0, hy0 - 0.004))
        rects.append((hx0 - 0.002, hx1 + 0.002, hy1 + 0.004, my1))

    # SW South-projection strip & SE South-projection bay
    rects.append((-3.80, 0.36, -8.74, -8.175))
    if include_se_bay:
        rects.append((0.72, 3.78, -9.18, -8.175))
    if include_east_wing:
        rects.append((3.785, 6.08, -2.98, 3.17))
        rects.append((3.785, 5.17, 3.175, 8.50))

    zm = 0.5 * (z0 + z1)
    for xa, xb, ya, yb in rects:
        if xb - xa > 0.02 and yb - ya > 0.02:
            mg.box(xa, xb, ya, yb, zm + 0.002, z1, mat_top)
            mg.box(xa, xb, ya, yb, z0, zm - 0.002, mat_bot)
    # Sloped North filler strip matching V00->V01 angle + South diagonal jog V07->V08 filler (100% airtight!)
    north_ring = [(-5.27, 8.115), (3.78, 8.115), (3.78, 8.455), (-5.27, 8.120)]
    mg.prism(north_ring, zm + 0.002, z1, mat_top)
    mg.prism(north_ring, z0, zm - 0.002, mat_bot)
    if include_se_bay:
        jog_ring = [(0.365, -8.175), (0.365, -8.74), (0.715, -9.16), (0.715, -8.175)]
        mg.prism(jog_ring, zm + 0.002, z1, mat_top)
        mg.prism(jog_ring, z0, zm - 0.002, mat_bot)


def add_stair_flight(mg: MeshGroup, M, x0, x1, y_start, y_end, z_start, z_end, n_steps=15, tread_mat=None, rail_mat=None, side_rail=True):
    """Build grounded closed-riser staircase with monolithic smooth sloped waist soffit & oak handrail."""
    m_tr = tread_mat or M["MC_Carpet_Oatmeal"]
    m_wd = rail_mat or M["MC_Oak_Victorian"]
    m_wh = M["MC_Trim_White"]
    dz = (z_end - z_start) / n_steps
    dy = (y_end - y_start) / n_steps
    # Treads & risers (inset 12 mm clear of stringer inner faces -> 0 SAT!)
    for i in range(n_steps):
        ya = y_start + i * dy
        yb = y_start + (i + 1) * dy
        ya_, yb_ = (ya, yb) if ya < yb else (yb, ya)
        zt = z_start + (i + 1) * dz
        zb = z_start + i * dz
        # Solid step block (tread + riser)
        mg.box(x0 + 0.046, x1 - 0.046, ya_, yb_, max(z_start + 0.008, zb - 0.04), zt - 0.008, m_tr)
    # Smooth monolithic sloped stringers + continuous sloped soffit underside (zero sawtooth!)
    sign_y = 1.0 if y_end > y_start else -1.0
    ang = math.atan2(z_end - z_start, abs(y_end - y_start))
    slope_len = math.hypot(y_end - y_start, z_end - z_start)
    cy = 0.5 * (y_start + y_end)
    cz = 0.5 * (z_start + z_end)
    for sx in (x0 + 0.018, x1 - 0.018):
        mg.box_rot((sx, cy, cz - 0.04), (0.032, slope_len, 0.24), (sign_y * ang, 0.0, 0.0), m_wd)
    # Continuous smooth sloped ceiling/waist soffit cleanly enclosing underside of steps
    mg.box_rot((0.5 * (x0 + x1), cy, cz - 0.14), (x1 - x0 - 0.072, slope_len - 0.04, 0.045), (sign_y * ang, 0.0, 0.0), M["MC_Ceiling_White"])
    # Sloped handrail & grounded balusters on the open (West = x0) side
    if side_rail:
        rx = x0 + 0.068
        mg.cyl((rx, y_start, z_start + 0.92), (rx, y_end, z_end + 0.92), 0.026, m_wd, segs=8)
        mg.box(rx - 0.045, rx + 0.045, y_start - 0.045, y_start + 0.045, z_start + 0.008, z_start + 1.02, m_wd)
        mg.box(rx - 0.045, rx + 0.045, y_end - 0.045, y_end + 0.045, z_end - 0.05, z_end + 1.02, m_wd)
        for i in range(1, n_steps):
            by = y_start + (i + 0.5) * dy
            bz0 = z_start + (i + 0.5) * dz - 0.02
            bz1 = z_start + (i + 0.5) * dz + 0.90
            mg.box(rx - 0.014, rx + 0.014, by - 0.014, by + 0.014, bz0, bz1, m_wh)


# ---------------------------------------------------------------------------
# LEVEL 0: BASEMENT — BUM Lounge (30_BSM/32_BSM), Laundry Room (33_BSM/34_BSM),
# Boiler / Mechanical Room & Basement Stair
# ---------------------------------------------------------------------------
def build_basement(mg_arch: MeshGroup, mg_furn: MeshGroup, M, col, root):
    z0, z1 = Z_BSM, Z_BSM_CLG
    # Basement floor slab (oatmeal carpet in South BUM, gray wood plank in North Laundry/Boiler; 10 mm above Z_BSM_BOT)
    zb = Z_BSM_BOT + 0.012
    mg_arch.box(-5.27, 3.78, -8.17, -0.40, zb, z0, M["MC_Carpet_Oatmeal"])
    mg_arch.box(-3.80, 0.36, -8.74, -8.175, zb, z0, M["MC_Carpet_Oatmeal"])
    mg_arch.box(0.72, 3.78, -9.18, -8.175, zb, z0, M["MC_Carpet_Oatmeal"])
    mg_arch.box(-5.27, 3.78, -0.395, 8.11, zb, z0, M["MC_Floor_GrayPlank"])
    mg_arch.box(3.785, 6.08, -2.98, 3.17, zb, z0, M["MC_Floor_GrayPlank"])
    mg_arch.box(3.785, 5.17, 3.175, 8.50, zb, z0, M["MC_Floor_GrayPlank"])

    # Sage vertical beadboard interior wall lining in BUM Lounge (West wall + real South wall bays, 0 gap!)
    mg_arch.box(-5.26, -5.22, -8.15, -0.48, z0 + 0.008, z1 - 0.014, M["MC_Wall_BSM_Sage"])
    mg_arch.box(-3.78, 0.34, -8.73, -8.69, z0 + 0.008, z1 - 0.014, M["MC_Wall_BSM_Sage"])
    mg_arch.box(0.74, 3.74, -9.17, -9.13, z0 + 0.008, z1 - 0.014, M["MC_Wall_BSM_Sage"])
    # White baseboards in BUM
    mg_arch.box(-5.212, -5.192, -8.08, -0.50, z0 + 0.008, z0 + 0.12, M["MC_Trim_White"])
    mg_arch.box(-3.74, 0.30, -8.682, -8.662, z0 + 0.008, z0 + 0.12, M["MC_Trim_White"])
    mg_arch.box(0.78, 3.70, -9.122, -9.102, z0 + 0.008, z0 + 0.12, M["MC_Trim_White"])

    # Boxed white structural ceiling beam running N-S down center of BUM (30_BSM & 32_BSM!)
    mg_arch.box(-0.95, -0.62, -8.10, -0.42, z1 - 0.34, z1 - 0.004, M["MC_Ceiling_White"])

    # Partition separating BUM Lounge (Y < -0.40) from North Laundry & Boiler Hall (12 mm below ceiling -> 0 SAT!)
    add_partition(mg_arch, -5.25, 3.76, -0.46, -0.34, z0 + 0.008, z1 - 0.012, M["MC_Wall_BSM_Sage"], M["MC_Brick_WhitePaint"],
                  door=(0.55, 0.96, 2.08, 0), trim_mat=M["MC_Trim_White"], bb_mat=M["MC_Trim_White"])
    # Olive X-braced barn door leaning/open beside BUM doorway (32_BSM!)
    mg_furn.box(1.12, 2.06, -0.53, -0.48, z0 + 0.02, z0 + 2.06, M["MC_BarnDoor_Olive"])
    mg_furn.cyl((1.16, -0.54, z0 + 0.06), (2.02, -0.54, z0 + 1.02), 0.028, M["MC_Walnut_Dark"], segs=6)
    mg_furn.cyl((2.02, -0.54, z0 + 0.06), (1.16, -0.54, z0 + 1.02), 0.028, M["MC_Walnut_Dark"], segs=6)
    # Partition separating Laundry Room (West, X < 1.20) from Boiler/Stair Hall (East)
    add_partition(mg_arch, 1.18, 1.30, -0.32, 8.08, z0, z1, M["MC_Brick_WhitePaint"], M["MC_Brick_WhitePaint"],
                  door=(2.10, 0.94, 2.08, 0), trim_mat=M["MC_Trim_White"])

    # --- BUM Lounge Furnishings (30_BSM & 32_BSM!) ---
    # Warm camel-tan L-shaped microfiber sectional sofa facing the East white-brick TV wall!
    add_sofa(mg_furn, M, -3.55, -4.35, z0, length=2.70, depth=0.96, yaw_deg=-90.0,
             mat=M["MC_Fabric_Camel"], pillow_mat=M["MC_Rug_Cream"])
    add_sofa(mg_furn, M, -1.75, -5.95, z0, length=2.30, depth=0.96, yaw_deg=0.0,
             mat=M["MC_Fabric_Camel"], pillow_mat=M["MC_Rug_Cream"])
    # Floating walnut wall shelf + framed 'M' art + white hopper-window valances on West wall
    mg_furn.box(-5.20, -4.96, -5.40, -3.00, z0 + 1.72, z0 + 1.76, M["MC_Walnut_Dark"])
    for wy in (-6.10, -2.10):
        mg_furn.box(-5.20, -5.12, wy - 0.55, wy + 0.55, z1 - 0.42, z1 - 0.08, M["MC_Fabric_Curtain"])
    # Industrial walnut & iron TV console + smart TV on East white-painted brick wall (32_BSM!)
    mg_furn.box(3.15, 3.68, -4.85, -3.25, z0 + 0.01, z0 + 0.04, M["MC_Iron_Black"])
    for sz in (0.14, 0.44, 0.74):
        mg_furn.box(3.16, 3.66, -4.82, -3.28, z0 + sz, z0 + sz + 0.032, M["MC_Oak_Victorian"])
    for sx in (3.18, 3.64):
        for sy in (-4.80, -3.30):
            mg_furn.box(sx - 0.015, sx + 0.015, sy - 0.015, sy + 0.015, z0 + 0.01, z0 + 0.76, M["MC_Iron_Black"])
    # Smart TV (jet-black screen!)
    mg_furn.box(3.38, 3.44, -4.65, -3.45, z0 + 0.84, z0 + 1.56, M["MC_Screen_Black"])
    mg_furn.box(3.32, 3.50, -4.20, -3.90, z0 + 0.78, z0 + 0.84, M["MC_Iron_Black"])
    # Basement North sloped filler strip + BUM coffee table & Laundry folding table
    mg_arch.prism([(-5.27, 8.115), (3.78, 8.115), (3.78, 8.455), (-5.27, 8.120)], zb, z0, M["MC_Floor_GrayPlank"])
    # Cozy BUM wooden coffee table & Laundry folding table
    mg_furn.box(-2.45, -1.25, -4.55, -3.75, z0 + 0.42, z0 + 0.46, M["MC_Oak_Victorian"])
    for cx in (-2.38, -1.32):
        for cy in (-4.48, -3.82):
            mg_furn.box(cx - 0.025, cx + 0.025, cy - 0.025, cy + 0.025, z0 + 0.008, z0 + 0.42, M["MC_Iron_Black"])
    mg_furn.box(-3.10, -1.70, 3.80, 4.70, z0 + 0.84, z0 + 0.88, M["MC_Cabinet_White"])
    for cx in (-3.04, -1.76):
        for cy in (3.86, 4.64):
            mg_furn.box(cx - 0.025, cx + 0.025, cy - 0.025, cy + 0.025, z0 + 0.008, z0 + 0.84, M["MC_Iron_Black"])
    for sy in (-1.15, -0.65):
        mg_furn.cyl((-4.95, sy, z0 + 0.01), (-5.16, sy, z0 + 1.85), 0.020, M["MC_Walnut_Dark"], segs=6)
    for rz in (0.45, 0.85, 1.25, 1.65):
        mg_furn.cyl((-5.00 - 0.08 * rz, -1.15, z0 + rz), (-5.00 - 0.08 * rz, -0.65, z0 + rz), 0.014, M["MC_Walnut_Dark"], segs=6)

    # --- Basement Laundry Room (33_BSM & 34_BSM!) ---
    # 3 white top-load washers & dryers along North-East wall (X = +0.25..+1.08, Y = 3.2..6.2)
    for idx, wy in enumerate((3.50, 4.45, 5.40)):
        mg_furn.box(0.28, 1.06, wy - 0.38, wy + 0.38, z0 + 0.01, z0 + 0.94, M["MC_Cabinet_White"])
        mg_furn.box(0.88, 1.06, wy - 0.36, wy + 0.36, z0 + 0.94, z0 + 1.12, M["MC_Cabinet_White"])
        mg_furn.box(0.34, 0.82, wy - 0.30, wy + 0.30, z0 + 0.944, z0 + 0.96, M["MC_Stainless"])
    # Extra white overflow fridge (33_BSM!)
    mg_furn.box(-2.40, -1.62, 7.15, 7.98, z0 + 0.01, z0 + 1.72, M["MC_Cabinet_White"])
    mg_furn.box(-2.36, -1.66, 7.12, 7.15, z0 + 1.18, z0 + 1.21, M["MC_Iron_Black"])
    # White member laundry cubby shelves along West wall (verticals strictly between shelves -> 0 SAT!)
    for sz in (0.04, 0.44, 0.84, 1.24):
        mg_furn.box(-5.18, -4.68, 1.20, 5.60, z0 + sz, z0 + sz + 0.028, M["MC_Cabinet_White"])
    for sy in (1.20, 2.30, 3.40, 4.50, 5.60):
        for sz in (0.04, 0.44, 0.84):
            mg_furn.box(-5.16, -4.70, sy - 0.015, sy + 0.015, z0 + sz + 0.032, z0 + sz + 0.396, M["MC_Cabinet_White"])
    # Black water-softener brine tank & twin resin tanks (33_BSM!)
    mg_furn.cyl((0.55, 1.35, z0 + 0.01), (0.55, 1.35, z0 + 1.08), 0.24, M["MC_Iron_Black"], segs=14)
    mg_furn.cyl((0.62, 0.65, z0 + 0.01), (0.62, 0.65, z0 + 1.38), 0.16, M["MC_Stainless"], segs=12)
    # Red fire-alarm panel & overhead insulated steam pipes
    mg_furn.box(-5.22, -5.06, 0.20, 0.68, z0 + 1.15, z0 + 1.75, M["MC_FireRed"])
    mg_furn.cyl((-5.15, 4.2, z1 - 0.22), (1.10, 4.2, z1 - 0.22), 0.065, M["MC_Fabric_Beige"], segs=10)

    # --- Boiler / Mechanical Room & Basement Stair (East North) ---
    mg_furn.box(3.55, 4.85, 5.40, 6.80, z0 + 0.01, z0 + 1.55, M["MC_Radiator_Green"])
    mg_furn.cyl((4.40, 4.20, z0 + 0.01), (4.40, 4.20, z0 + 1.65), 0.28, M["MC_Stainless"], segs=14)
    # Basement staircase rising South-to-North from Y=+0.45 (BSM) to Y=+3.45 (1F) in X=+1.95..+3.05
    add_stair_flight(mg_arch, M, 1.98, 3.04, 0.55, 3.40, z0, Z_F1, n_steps=14,
                     tread_mat=M["MC_Oak_Victorian"], rail_mat=M["MC_Oak_Victorian"])

    # Physical ceiling fixtures + paired invisible native Cycles AREA lights (Basement)
    for lx, ly in ((-2.2, -5.8), (-2.2, -2.5), (1.4, -5.8), (1.4, -2.5)):
        add_recessed_can(mg_arch, M, lx, ly, z1)
        add_native_light(col, root, f"LT_BSM_BUM_{lx:.0f}_{ly:.0f}", (lx, ly, z1 - 0.08), 85.0, 0.9, 0.9)
    add_linear_fixture(mg_arch, M, -2.2, 4.0, z1, length=1.4, along_x=False)
    add_native_light(col, root, "LT_BSM_Laundry", (-2.2, 4.0, z1 - 0.10), 140.0, 1.2, 1.6)
    add_linear_fixture(mg_arch, M, 3.4, 5.0, z1, length=1.2, along_x=False)
    add_native_light(col, root, "LT_BSM_Boiler", (3.4, 5.0, z1 - 0.10), 110.0, 1.0, 1.4)


# ---------------------------------------------------------------------------
# LEVEL 1: FIRST FLOOR — Foyer w/ 'M' Tile, Formal Living Room w/ Fireplace & Piano,
# Blush-Pink Study/Dining w/ Pocket Doors & Bay Window, PC '20 Kitchen,
# Office, Guest Bath & Guest Bedroom!
# ---------------------------------------------------------------------------
def build_first_floor(mg_arch: MeshGroup, mg_furn: MeshGroup, M, col, root):
    z0, z1 = Z_F1, Z_F1_CLG
    # 1F floor slab with clean cutout over basement stair (X=1.95..3.08, Y=0.45..3.45)
    add_floor_with_cutout(mg_arch, Z_BSM_CLG, z0, M["MC_Floor_Hardwood"], M["MC_Ceiling_White"],
                          hole=(1.95, 3.08, 0.45, 3.45))
    # 1F West Dining Bay Window floor & ceiling inside the bay (-6.04..-5.62, -2.62..-0.58; clean 16 mm clear!)
    mg_arch.box(-6.04, -5.62, -2.62, -0.58, Z_BSM_CLG + 0.02, z0 - 0.016, M["MC_Floor_Hardwood"])
    mg_arch.box(-6.04, -5.62, -2.62, -0.58, z1 - 0.095, z1 - 0.024, M["MC_Ceiling_White"])

    # --- Signature Foyer White Tile Floor + Burgundy-Rose 'M' Mosaic Inlay (01_1F!) ---
    # Raised 8 mm cleanly above z0 floor slab over SE Foyer (X = +0.76..+3.74, Y = -9.14..-6.20)
    mg_arch.box(0.76, 3.74, -9.14, -6.20, z0 + 0.008, z0 + 0.018, M["MC_Tile_White"])
    # Bold geometric rose-tile 'M' mosaic in center of foyer floor (non-overlapping segments -> 0 SAT!)
    mx, my = 2.25, -7.65
    mg_arch.box(mx - 0.56, mx - 0.36, my - 0.54, my + 0.54, z0 + 0.026, z0 + 0.032, M["MC_Tile_RoseM"])
    mg_arch.box(mx + 0.36, mx + 0.56, my - 0.54, my + 0.54, z0 + 0.026, z0 + 0.032, M["MC_Tile_RoseM"])
    mg_arch.box(mx - 0.32, mx - 0.08, my + 0.14, my + 0.36, z0 + 0.026, z0 + 0.032, M["MC_Tile_RoseM"])
    mg_arch.box(mx + 0.08, mx + 0.32, my + 0.14, my + 0.36, z0 + 0.026, z0 + 0.032, M["MC_Tile_RoseM"])
    mg_arch.box(mx - 0.10, mx + 0.10, my - 0.10, my + 0.12, z0 + 0.026, z0 + 0.032, M["MC_Tile_RoseM"])
    # Dark entry doormat inside East entry door
    mg_furn.box(3.05, 3.68, -8.35, -7.45, z0 + 0.026, z0 + 0.042, M["MC_Tile_Slate"])

    # --- Kitchen Gray Wood-Plank Floor Overlay (North rear, Y = +3.60..+8.08, strictly clear of South wall!) ---
    mg_arch.box(-5.24, 3.74, 3.60, 8.08, z0 + 0.008, z0 + 0.018, M["MC_Floor_GrayPlank"])
    mg_arch.box(3.76, 5.14, 3.60, 8.46, z0 + 0.008, z0 + 0.018, M["MC_Floor_GrayPlank"])

    # --- Interior Partitions (Rich Victorian Golden-Oak Casings & Tall Baseboards!) ---
    m_oak = M["MC_Oak_Victorian"]
    # 1. Spine wall X = +0.58 separating West Living/Study from East Foyer/Hall
    add_partition(mg_arch, 0.52, 0.66, -8.80, -3.20, z0, z1, M["MC_Wall_Sage"], M["MC_Wall_Cream"],
                  door=(-5.30, 1.30, 2.38, 0), trim_mat=m_oak, bb_mat=m_oak)
    add_partition(mg_arch, 0.52, 0.66, -3.18, 3.48, z0, z1, M["MC_Wall_Blush"], M["MC_Wall_Cream"],
                  door=(0.35, 1.25, 2.38, 0), trim_mat=m_oak, bb_mat=m_oak)
    # 2. Pocket-Door Wall Y = -3.20 separating Formal Living Room (Sage) & Study/Dining Room (Blush)!
    add_partition(mg_arch, -5.24, 0.50, -3.28, -3.12, z0, z1, M["MC_Wall_Sage"], M["MC_Wall_Blush"],
                  door=(-2.40, 1.95, 2.40, 0), trim_mat=m_oak, bb_mat=m_oak)
    # Iconic 7-panel Victorian oak pocket doors peeking slightly out of pocket jambs (09_1F!)
    for sx in (-3.28, -1.52):
        mg_furn.box(sx - 0.14, sx + 0.14, -3.22, -3.18, z0 + 0.01, z0 + 2.36, m_oak)
    # 3. Kitchen South Wall Y = +3.50 separating Study/Hall from Remodeled PC '20 Kitchen
    add_partition(mg_arch, -5.24, 5.14, 3.44, 3.56, z0, z1, M["MC_Wall_Blush"], M["MC_Wall_KitchenGray"],
                  door=(0.95, 1.35, 2.35, 0), trim_mat=m_oak, bb_mat=m_oak)
    # 4. East 1F Suite Wall X = +3.74 separating Hall/Stairs from Office, Guest Bath & Guest Bedroom
    add_partition(mg_arch, 3.68, 3.80, -3.00, 3.42, z0, z1, M["MC_Wall_Cream"], M["MC_Wall_Cream"],
                  door=(-1.75, 0.88, 2.25, 38), trim_mat=m_oak, bb_mat=m_oak)
    # Cross dividers inside East Suite: Office (Y=-2.98..-0.55), Guest Bath (-0.55..+1.10), Guest Bedroom (+1.10..+3.40)
    add_partition(mg_arch, 3.82, 6.06, -0.60, -0.50, z0, z1, M["MC_Wall_Cream"], M["MC_Wall_SkyBlue"],
                  door=(4.45, 0.78, 2.15, 0), trim_mat=M["MC_Trim_White"], bb_mat=M["MC_Trim_White"])
    add_partition(mg_arch, 3.82, 6.06, 1.06, 1.16, z0, z1, M["MC_Wall_SkyBlue"], M["MC_Wall_Cream"],
                  door=(4.45, 0.78, 2.15, 0), trim_mat=M["MC_Trim_White"], bb_mat=M["MC_Trim_White"])

    # --- 1F Main Staircase Rising to 2F (X = +1.98..+3.08, Y = -3.80..+0.25; 10 mm clear of cutout!) ---
    add_stair_flight(mg_arch, M, 1.98, 3.06, -3.80, 0.25, z0, Z_F2, n_steps=16,
                     tread_mat=M["MC_Carpet_Oatmeal"], rail_mat=m_oak, side_rail=True)
    # Guardrail along open basement stair well on 1F (X = 1.94, Y = 0.45..3.45)
    mg_arch.box(1.90, 1.98, 0.45, 3.45, z0 + 0.90, z0 + 0.96, m_oak)
    by = 0.60
    while by < 3.40:
        mg_arch.box(1.925, 1.955, by - 0.014, by + 0.014, z0 + 0.01, z0 + 0.90, M["MC_Trim_White"])
        by += 0.14

    # --- FOYER FURNISHINGS (01_1F, 02_1F, 03_1F!) ---
    add_radiator(mg_furn, M, 1.55, -8.88, z0 + 0.012, length=0.92, along_x=True, green=True)
    # Small green foyer bench beside radiator
    mg_furn.box(0.82, 1.24, -8.70, -7.75, z0 + 0.42, z0 + 0.47, M["MC_Radiator_Green"])
    for bx in (0.86, 1.20):
        for by in (-8.66, -7.79):
            mg_furn.box(bx - 0.02, bx + 0.02, by - 0.02, by + 0.02, z0 + 0.012, z0 + 0.42, M["MC_Radiator_Green"])
    # Maclure Fire-Safety Tagboard on Foyer West wall (X = 0.68, facing East!)
    mg_furn.quad((0.68, -6.95, z0 + 1.15), (0.68, -6.35, z0 + 1.15), (0.68, -6.35, z0 + 2.05), (0.68, -6.95, z0 + 2.05), M["MC_Tex_Tagboard"])

    # --- FORMAL LIVING ROOM FURNISHINGS (04_1F, 05_1F, 06_1F!) ---
    # 1. Original 1900 Victorian Fireplace Mantel & Tall Overmantel Mirror on North wall (30 mm clear of pocket door trim!)
    fx, fy = -0.62, -3.56
    # Chimney breast projection (strictly clear of pocket door casing at X=-1.30!)
    mg_arch.box(fx - 0.62, fx + 0.62, fy, -3.31, z0 + 0.008, z1 - 0.008, M["MC_Wall_Cream"])
    # White glazed subway-brick hearth & surround (04_1F!)
    mg_furn.box(fx - 0.78, fx + 0.78, fy - 0.44, fy, z0 + 0.008, z0 + 0.045, M["MC_Subway_Tile"])
    mg_furn.box(fx - 0.80, fx + 0.80, fy - 0.49, fy - 0.45, z0 + 0.008, z0 + 0.055, m_oak)
    mg_furn.box(fx - 0.56, fx + 0.56, fy - 0.14, fy, z0 + 0.048, z0 + 1.26, M["MC_Subway_Tile"])
    # Cast-iron arched coal grate insert
    mg_furn.box(fx - 0.30, fx + 0.30, fy - 0.18, fy - 0.14, z0 + 0.05, z0 + 0.88, M["MC_Iron_Black"])
    # Dark-walnut Corinthian columns, mantel shelf & tall overmantel mirror!
    m_wl = M["MC_Walnut_Dark"]
    for sx in (fx - 0.66, fx + 0.66):
        mg_furn.box(sx - 0.10, sx + 0.10, fy - 0.24, fy, z0 + 0.048, z0 + 0.26, m_wl)
        mg_furn.cyl((sx, fy - 0.12, z0 + 0.26), (sx, fy - 0.12, z0 + 1.28), 0.075, m_wl, segs=12)
        mg_furn.cyl((sx, fy - 0.12, z0 + 1.42), (sx, fy - 0.12, z0 + 2.48), 0.065, m_wl, segs=12)
    mg_furn.box(fx - 0.80, fx + 0.80, fy - 0.30, fy, z0 + 1.28, z0 + 1.42, m_wl)
    mg_furn.box(fx - 0.78, fx + 0.78, fy - 0.26, fy, z0 + 2.48, z0 + 2.66, m_wl)
    mg_furn.box(fx - 0.54, fx + 0.54, fy - 0.10, fy - 0.06, z0 + 1.44, z0 + 2.46, M["MC_Mirror"])
    # 2. Upright Walnut Piano & Bench against West wall (04_1F, 06_1F!)
    px, py = -4.85, -4.60
    mg_furn.box(px - 0.34, px + 0.28, py - 0.74, py + 0.74, z0 + 0.01, z0 + 1.18, m_wl)
    mg_furn.box(px + 0.28, px + 0.50, py - 0.72, py + 0.72, z0 + 0.68, z0 + 0.78, m_wl)
    mg_furn.box(px + 0.30, px + 0.48, py - 0.64, py + 0.64, z0 + 0.782, z0 + 0.81, M["MC_Porcelain"])
    # Piano bench
    mg_furn.box(px + 0.62, px + 0.98, py - 0.42, py + 0.42, z0 + 0.46, z0 + 0.51, m_wl)
    for bx in (px + 0.65, px + 0.95):
        for by in (py - 0.38, py + 0.38):
            mg_furn.box(bx - 0.02, bx + 0.02, by - 0.02, by + 0.02, z0 + 0.01, z0 + 0.46, m_wl)
    # 3. Cream Shag Rug, Tailored Beige Sofa (under South window), Dark Espresso Coffee Table & Parlor Chairs
    mg_furn.box(-3.65, -0.55, -7.25, -4.75, z0 + 0.004, z0 + 0.022, M["MC_Rug_Cream"])
    add_sofa(mg_furn, M, -2.15, -7.85, z0, length=2.25, depth=0.88, yaw_deg=0.0,
             mat=M["MC_Fabric_Beige"], pillow_mat=M["MC_Fabric_Blush"])
    # Espresso coffee table w/ floral vase
    mg_furn.box(-2.80, -1.50, -6.45, -5.65, z0 + 0.44, z0 + 0.49, m_wl)
    for cx in (-2.74, -1.56):
        for cy in (-6.39, -5.71):
            mg_furn.box(cx - 0.028, cx + 0.028, cy - 0.028, cy + 0.028, z0 + 0.024, z0 + 0.44, m_wl)
    # Delicate multi-bloom floral bouquet in glass vase on coffee table (04_1F!)
    mg_furn.cyl((-2.15, -6.05, z0 + 0.49), (-2.15, -6.05, z0 + 0.65), 0.055, M["MC_Radiator_Green"], segs=14, r_top=0.072)
    for fi in range(9):
        fa = fi * 2.39996
        fr = 0.025 + 0.075 * ((fi % 3) / 2.0)
        fz = z0 + 0.70 + 0.05 * math.sin(fi * 1.9)
        fx_, fy_ = -2.15 + fr * math.cos(fa), -6.05 + fr * math.sin(fa)
        mg_furn.cyl((-2.15, -6.05, z0 + 0.62), (fx_, fy_, fz), 0.005, M["MC_Foliage_Green"], segs=5)
        fmat = M["MC_Flower_Pink"] if fi % 3 != 0 else M["MC_Cabinet_White"]
        mg_furn.box_rot((fx_, fy_, fz + 0.01), (0.048, 0.048, 0.028), (0.3 * math.cos(fa), 0.3 * math.sin(fa), fa), fmat)
    # Two oval-back parlor chairs on West side + white radiator
    add_dining_chair(mg_furn, M, -4.45, -6.30, z0, yaw_deg=0.0, frame_mat=M["MC_Oak_Victorian"], seat_mat=M["MC_Fabric_Beige"])
    add_dining_chair(mg_furn, M, -4.45, -7.10, z0, yaw_deg=0.0, frame_mat=M["MC_Oak_Victorian"], seat_mat=M["MC_Fabric_Beige"])
    add_radiator(mg_furn, M, -5.06, -7.65, z0, length=0.95, along_x=False, green=False)
    # Framed botanical art on East wall of Living Room
    mg_furn.box(0.47, 0.50, -7.45, -6.75, z0 + 1.35, z0 + 2.20, m_oak)
    mg_furn.quad((0.462, -6.78, z0 + 1.39), (0.462, -7.42, z0 + 1.39), (0.462, -7.42, z0 + 2.16), (0.462, -6.78, z0 + 2.16), M["MC_Tex_ArtHome"])

    # --- BLUSH-PINK STUDY / COMMUNAL DINING ROOM (07_1F, 08_1F, 09_1F!) ---
    # Navy & white rug + white formal dining/study table + 6 white cane-back chairs
    mg_furn.box(-4.20, -1.10, -1.95, 1.65, z0 + 0.004, z0 + 0.022, M["MC_Rug_Navy"])
    mg_furn.box(-3.40, -2.00, -1.25, 1.05, z0 + 0.74, z0 + 0.80, M["MC_Cabinet_White"])
    for tx in (-3.32, -2.08):
        for ty in (-1.17, 0.97):
            mg_furn.box(tx - 0.035, tx + 0.035, ty - 0.035, ty + 0.035, z0 + 0.024, z0 + 0.74, M["MC_Cabinet_White"])
    for ty in (-0.80, 0.00, 0.80):
        add_dining_chair(mg_furn, M, -3.72, ty, z0 + 0.02, yaw_deg=0.0)
        add_dining_chair(mg_furn, M, -1.68, ty, z0 + 0.02, yaw_deg=180.0)
    # Iconic Floating White Studying Bar on North wall (Y = +2.88..+3.42, X = -4.80..-1.30, 08_1F!)
    mg_furn.box(-4.75, -1.35, 2.86, 3.42, z0 + 0.96, z0 + 1.01, M["MC_Cabinet_White"])
    mg_furn.box(-4.75, -1.35, 3.16, 3.42, z0 + 1.72, z0 + 1.76, M["MC_Cabinet_White"])
    # 4 chrome-base ivory swivel bar stools (08_1F!)
    for bx in (-4.30, -3.45, -2.60, -1.75):
        mg_furn.cyl((bx, 2.72, z0 + 0.005), (bx, 2.72, z0 + 0.03), 0.20, M["MC_Stainless"], segs=14)
        mg_furn.cyl((bx, 2.72, z0 + 0.03), (bx, 2.72, z0 + 0.68), 0.025, M["MC_Stainless"], segs=10)
        mg_furn.box(bx - 0.19, bx + 0.19, 2.54, 2.90, z0 + 0.68, z0 + 0.74, M["MC_Fabric_Beige"])
        mg_furn.box(bx - 0.19, bx + 0.19, 2.54, 2.60, z0 + 0.74, z0 + 1.02, M["MC_Fabric_Beige"])
    # 'WELCOME TO MACLURE' black letterboard on Studying Bar!
    mg_furn.quad((-4.58, 3.36, z0 + 1.04), (-4.18, 3.36, z0 + 1.04), (-4.18, 3.36, z0 + 1.44), (-4.58, 3.36, z0 + 1.44), M["MC_Tex_WelcomeBoard"])

    # --- PC '20 REMODELED KITCHEN (12_1F, 13_1F, 14_1F!; articulated shaker doors, handles & solid wall behind ranges!) ---
    zk = z0 + 0.020
    mg_furn.box(-5.22, -4.58, 3.65, 5.20, zk, z0 + 0.88, M["MC_Cabinet_Gray"])
    mg_furn.box(-5.22, -4.58, 6.00, 7.95, zk, z0 + 0.88, M["MC_Cabinet_Gray"])
    mg_furn.box(-5.22, -4.58, 5.20, 6.00, zk, z0 + 0.64, M["MC_Cabinet_Gray"])  # cabinet under hollow sink
    # Articulated shaker door fronts + matte-black handles + stainless dishwasher (dedicated bay -> 0 SAT!)
    for dy in (4.05, 4.78, 7.30):
        mg_furn.box(-4.575, -4.558, dy - 0.30, dy + 0.30, z0 + 0.10, z0 + 0.82, M["MC_Cabinet_Gray"])
        mg_furn.box(-4.552, -4.538, dy + 0.18, dy + 0.21, z0 + 0.64, z0 + 0.78, M["MC_Iron_Black"])
    mg_furn.box(-4.575, -4.555, 6.08, 6.72, z0 + 0.06, z0 + 0.85, M["MC_Stainless"])  # dishwasher
    mg_furn.box(-5.23, -4.55, 3.64, 5.22, z0 + 0.882, z0 + 0.92, M["MC_Quartz_White"])
    mg_furn.box(-5.23, -4.55, 5.98, 7.96, z0 + 0.882, z0 + 0.92, M["MC_Quartz_White"])
    mg_furn.box(-5.23, -5.06, 5.22, 5.98, z0 + 0.882, z0 + 0.92, M["MC_Quartz_White"])
    mg_furn.box(-4.65, -4.55, 5.22, 5.98, z0 + 0.882, z0 + 0.92, M["MC_Quartz_White"])
    # Countertop black microwave (14_1F)
    mg_furn.box(-5.16, -4.68, 6.65, 7.22, z0 + 0.928, z0 + 1.24, M["MC_Iron_Black"])
    # Recessed stainless sink basin + high-arc spring sprayer (14_1F!)
    mg_furn.box(-5.06, -4.65, 5.22, 5.98, z0 + 0.65, z0 + 0.68, M["MC_Stainless"])
    mg_furn.cyl((-5.14, 5.60, z0 + 0.92), (-5.14, 5.60, z0 + 1.38), 0.018, M["MC_Stainless"], segs=8)
    mg_furn.cyl((-5.14, 5.60, z0 + 1.38), (-4.92, 5.60, z0 + 1.24), 0.015, M["MC_Stainless"], segs=8)
    # Subway tile backsplash & white upper shaker cabinets w/ handles on West wall
    mg_furn.box(-5.23, -5.19, 3.65, 7.95, z0 + 0.928, z0 + 1.48, M["MC_Subway_Tile"])
    mg_furn.box(-5.23, -4.86, 3.65, 5.05, z0 + 1.50, z0 + 2.38, M["MC_Cabinet_White"])
    mg_furn.box(-5.23, -4.86, 6.20, 7.95, z0 + 1.50, z0 + 2.38, M["MC_Cabinet_White"])
    for dy in (4.05, 4.70, 6.60, 7.45):
        mg_furn.box(-4.855, -4.840, dy - 0.28, dy + 0.28, z0 + 1.54, z0 + 2.34, M["MC_Cabinet_White"])
        mg_furn.box(-4.834, -4.820, dy + 0.16, dy + 0.19, z0 + 1.62, z0 + 1.78, M["MC_Stainless"])
    # Twin side-by-side black commercial gas ranges + stainless hood against SOLID North wall (X = -0.35..+1.35, ZERO window behind!)
    for rx in (0.08, 0.96):
        mg_furn.box(rx - 0.42, rx + 0.42, 7.45, 8.25, zk, z0 + 0.92, M["MC_Iron_Black"])
        mg_furn.box(rx - 0.42, rx + 0.42, 8.10, 8.25, z0 + 0.928, z0 + 1.18, M["MC_Iron_Black"])
        mg_furn.box(rx - 0.34, rx + 0.34, 7.42, 7.445, z0 + 0.18, z0 + 0.72, M["MC_Screen_Black"])
        mg_furn.cyl((rx - 0.30, 7.38, z0 + 0.76), (rx + 0.30, 7.38, z0 + 0.76), 0.014, M["MC_Stainless"], segs=8)
        # Cast-iron burner grates & control knobs
        for gx in (rx - 0.22, rx + 0.22):
            for gy in (7.64, 7.94):
                mg_furn.box(gx - 0.14, gx + 0.14, gy - 0.11, gy + 0.11, z0 + 0.928, z0 + 0.955, M["MC_Iron_Black"])
        for kx in (-0.28, -0.14, 0.0, 0.14, 0.28):
            mg_furn.cyl((rx + kx, 7.40, z0 + 0.86), (rx + kx, 7.44, z0 + 0.86), 0.018, M["MC_Stainless"], segs=8)
    # Brushed-stainless exhaust canopy hood centered over twin ranges
    mg_furn.box(-0.42, 1.46, 7.48, 8.28, z0 + 1.88, z0 + 2.18, M["MC_Stainless"])
    mg_furn.box(0.12, 0.92, 7.78, 8.28, z0 + 2.185, z1 - 0.012, M["MC_Stainless"])
    # Central gray shaker Kitchen Island w/ articulated door panels & black pulls + white quartz top (12_1F!)
    mg_furn.box(-2.45, -0.75, 5.05, 6.15, zk, z0 + 0.88, M["MC_Cabinet_Gray"])
    for ix in (-2.05, -1.15):
        mg_furn.box(ix - 0.36, ix + 0.36, 5.03, 5.045, z0 + 0.10, z0 + 0.82, M["MC_Cabinet_Gray"])
        mg_furn.box(ix - 0.08, ix + 0.08, 5.012, 5.025, z0 + 0.72, z0 + 0.75, M["MC_Iron_Black"])
    mg_furn.box(-2.52, -0.68, 4.98, 6.22, z0 + 0.882, z0 + 0.93, M["MC_Quartz_White"])
    # Double-door stainless commercial refrigerator on East kitchen wall (13_1F!)
    mg_furn.box(3.82, 5.05, 6.60, 7.95, zk, z0 + 2.15, M["MC_Stainless"])
    mg_furn.box(3.79, 3.815, 6.95, 7.60, z0 + 0.85, z0 + 1.65, M["MC_Iron_Black"])
    # Late Plate Chalkboard on South kitchen wall (faces +Y -> right-to-left X so text reads right-way-round!)
    mg_furn.quad((-0.15, 3.59, z0 + 1.15), (-0.85, 3.59, z0 + 1.15), (-0.85, 3.59, z0 + 2.15), (-0.15, 3.59, z0 + 2.15), M["MC_Tex_Chalkboard"])
    # Coffee corner counter on East kitchen alcove (13_1F!)
    mg_furn.box(3.85, 5.10, 3.65, 5.05, zk, z0 + 0.88, M["MC_Cabinet_Gray"])
    mg_furn.box(3.82, 5.12, 3.62, 5.08, z0 + 0.882, z0 + 0.92, M["MC_Quartz_White"])
    mg_furn.box(4.55, 5.10, 3.65, 5.05, z0 + 1.50, z0 + 2.34, M["MC_Cabinet_White"])
    # Fire extinguisher
    mg_furn.cyl((3.88, 5.45, z0 + 1.05), (3.88, 5.45, z0 + 1.55), 0.075, M["MC_FireRed"], segs=12)

    # --- 1F EAST SUITE: OFFICE, GUEST BATH & GUEST BEDROOM (11_1F, 15_1F, 16_1F!) ---
    # PC '21 Office (X = 3.82..6.06, Y = -2.96..-0.62)
    add_desk(mg_furn, M, 5.45, -1.80, z0, w=1.25, d=0.64, yaw_deg=-90.0, desk_mat=M["MC_Oak_Victorian"])
    add_swivel_chair(mg_furn, M, 4.78, -1.80, z0, yaw_deg=0.0, seat_mat=M["MC_Iron_Black"])
    # Framed Maclure Cooperative Sisterhood Composite on Office South wall (faces +Y -> right-to-left X!)
    mg_furn.box(4.45, 5.65, -2.94, -2.90, z0 + 1.25, z0 + 2.15, m_oak)
    mg_furn.quad((5.61, -2.89, z0 + 1.29), (4.49, -2.89, z0 + 1.29), (4.49, -2.89, z0 + 2.11), (5.61, -2.89, z0 + 2.11), M["MC_Tex_Composite"])
    # Sky-Blue Guest Bath (X = 3.82..6.06, Y = -0.48..+1.04, 15_1F!)
    add_hollow_sink(mg_furn, M, 4.90, -0.22, z0, w=0.56, d=0.44, yaw_deg=0.0, pedestal=True)
    mg_furn.box(4.58, 5.22, -0.47, -0.44, z0 + 1.15, z0 + 1.95, M["MC_Mirror"])
    add_toilet(mg_furn, M, 5.55, 0.28, z0, yaw_deg=90.0)
    mg_furn.box(5.15, 6.04, 0.42, 1.02, z0 + 0.005, z0 + 0.14, M["MC_Porcelain"])
    # PC '21 Guest Bedroom (X = 3.82..6.06, Y = 1.18..3.40, 16_1F! Headboard clear of East window casing)
    add_bed(mg_furn, M, 4.92, 2.35, z0, w=1.42, length=1.95, yaw_deg=90.0, quilt_mat=M["MC_Fabric_Beige"], frame_mat=M["MC_Walnut_Dark"])

    # --- 1F Physical Ceiling Luminaires + Paired Invisible Native Cycles AREA Lights ---
    add_dome_light(mg_arch, M, 2.25, -7.65, z1)
    add_native_light(col, root, "LT_1F_Foyer", (2.25, -7.65, z1 - 0.16), 115.0, 0.8, 0.8)
    add_dome_light(mg_arch, M, 1.45, -2.10, z1)
    add_native_light(col, root, "LT_1F_Hall", (1.45, -2.10, z1 - 0.16), 115.0, 0.8, 1.4)
    add_ceiling_fan(mg_arch, M, -2.25, -6.00, z1)
    add_native_light(col, root, "LT_1F_Living", (-2.25, -6.00, z1 - 0.46), 175.0, 1.8, 1.8)
    add_ceiling_fan(mg_arch, M, -2.45, 0.10, z1)
    add_native_light(col, root, "LT_1F_StudyDining", (-2.45, 0.10, z1 - 0.46), 175.0, 1.8, 1.8)
    add_linear_fixture(mg_arch, M, -2.20, 5.75, z1, length=1.50, along_x=True)
    add_native_light(col, root, "LT_1F_KitchenW", (-2.20, 5.75, z1 - 0.12), 185.0, 2.2, 1.8)
    add_linear_fixture(mg_arch, M, 2.40, 5.75, z1, length=1.40, along_x=True)
    add_native_light(col, root, "LT_1F_KitchenE", (2.40, 5.75, z1 - 0.12), 165.0, 1.8, 1.8)
    add_dome_light(mg_arch, M, 4.95, -1.80, z1, radius=0.14)
    add_native_light(col, root, "LT_1F_Office", (4.95, -1.80, z1 - 0.16), 95.0, 0.8, 0.8)
    add_dome_light(mg_arch, M, 4.95, 0.25, z1, radius=0.13)
    add_native_light(col, root, "LT_1F_GuestBath", (4.95, 0.25, z1 - 0.16), 80.0, 0.6, 0.6)
    add_dome_light(mg_arch, M, 4.95, 2.25, z1, radius=0.15)
    add_native_light(col, root, "LT_1F_GuestBed", (4.95, 2.25, z1 - 0.16), 100.0, 0.9, 0.9)


# ---------------------------------------------------------------------------
# LEVEL 2: SECOND FLOOR — 'The Tea' (5-man SW), 'The Yeehaw Room' (SE),
# 'The Burrow' (West mid), 'The Boxcar' (NW), 'The Pink Room' (NE),
# Second Floor Community Bathroom (2 Showers, 3 Stalls, Double Vanity, 26_2F!)
# ---------------------------------------------------------------------------
def build_second_floor(mg_arch: MeshGroup, mg_furn: MeshGroup, M, col, root):
    z0, z1 = Z_F2, Z_F2_CLG
    # 2F floor slab with clean cutout over main staircase (X=1.95..3.12, Y=-3.85..+0.30)
    add_floor_with_cutout(mg_arch, Z_F1_CLG, z0, M["MC_Floor_Hardwood"], M["MC_Ceiling_White"],
                          hole=(1.95, 3.12, -3.85, 0.30))
    # Dark slate tile floor overlay in 2F Community Bathroom (strictly clear of West doorway trim at X=3.26!)
    mg_arch.box(3.29, 6.04, -2.94, 3.14, z0 + 0.008, z0 + 0.018, M["MC_Tile_Slate"])

    m_wh = M["MC_Trim_White"]
    m_oak = M["MC_Oak_Victorian"]

    # --- 2F Interior Partitions ---
    # South bedrooms boundary wall Y = -3.95 (doorways strictly clear of perpendicular spine walls -> 0 SAT!)
    add_partition(mg_arch, -5.24, 0.44, -4.01, -3.89, z0, z1, M["MC_Wall_Lavender"], M["MC_Wall_Cream"],
                  door=(-1.55, 0.90, 2.18, 35), trim_mat=m_wh, bb_mat=m_wh)
    add_partition(mg_arch, 0.60, 3.76, -4.01, -3.89, z0, z1, M["MC_Wall_BlueGray"], M["MC_Wall_Cream"],
                  door=(1.25, 0.90, 2.18, -32), trim_mat=m_wh, bb_mat=m_wh)
    # Divider between 'The Tea' (SW, X < 0.52) and 'Yeehaw Room' (SE, X > 0.52)
    add_partition(mg_arch, 0.46, 0.58, -8.80, -4.02, z0, z1, M["MC_Wall_Lavender"], M["MC_Wall_BlueGray"],
                  trim_mat=m_wh, bb_mat=m_wh)
    # West Hall spine wall X = -0.85 separating 'The Burrow' from Central 2F Hall (30 mm clear at both ends!)
    add_partition(mg_arch, -0.91, -0.79, -3.86, 2.16, z0, z1, M["MC_Wall_Cream"], M["MC_Wall_Cream"],
                  door=(-0.85, 0.90, 2.18, 30), trim_mat=m_wh, bb_mat=m_wh)
    # North study rooms boundary Y = +2.25 for West/Hall, and Y = +3.24 for East 2F Bath (enclosing double vanity inside Bath!)
    add_partition(mg_arch, -5.24, 0.24, 2.19, 2.31, z0, z1, M["MC_Wall_Cream"], M["MC_Wall_Cream"],
                  door=(-0.45, 0.90, 2.18, 30), trim_mat=m_wh, bb_mat=m_wh)
    add_partition(mg_arch, 0.40, 3.10, 2.19, 2.31, z0, z1, M["MC_Wall_Cream"], M["MC_Wall_Blush"],
                  door=(1.20, 0.90, 2.18, -30), trim_mat=m_wh, bb_mat=m_wh)
    add_partition(mg_arch, 3.26, 5.14, 3.18, 3.30, z0, z1, M["MC_Wall_Cream"], M["MC_Wall_Blush"],
                  trim_mat=m_wh, bb_mat=m_wh)
    add_partition(mg_arch, 0.26, 0.38, 2.32, 8.08, z0, z1, M["MC_Wall_Cream"], M["MC_Wall_Blush"],
                  trim_mat=m_wh, bb_mat=m_wh)
    # 2F Community Bathroom West wall X = +3.18 (Y = -2.96..+3.16 -> encloses full Bath including North double vanity!)
    add_partition(mg_arch, 3.12, 3.24, -2.96, 3.16, z0, z1, M["MC_Wall_Cream"], M["MC_Wall_Cream"],
                  door=(1.15, 0.88, 2.18, -38), trim_mat=M["MC_Stall_Navy"], bb_mat=m_wh)

    # --- 2F Main Stair Guardrail + Stair Ascending to 3F Cold Air Dorm (CAD)! ---
    # 2F guardrail on West side of main stair cutout (X = 1.92, Y = -3.85..+0.30)
    mg_arch.box(1.88, 1.96, -3.85, 0.30, z0 + 0.92, z0 + 0.98, m_oak)
    by = -3.72
    while by < 0.22:
        mg_arch.box(1.905, 1.935, by - 0.014, by + 0.014, z0 + 0.01, z0 + 0.92, m_wh)
        by += 0.14
    # Staircase rising from 2F (Y=+0.35) North up into 3F CAD (Y=+2.15? Wait: let's run 2F->3F stair in X=+1.95..+3.02, Y=-3.35..+0.25? No, put CAD stair cleanly in X=+0.50..+1.52, Y=-3.65..+0.20 rising South-to-North so it never collides with 1F->2F stair!)
    add_stair_flight(mg_arch, M, 0.55, 1.55, -3.55, 0.25, z0, Z_F3, n_steps=15,
                     tread_mat=M["MC_Floor_Hardwood"], rail_mat=m_wh, side_rail=True)

    # Hallway 'Proud to be a Lady of Maclure!' & Duties Board (19_2F, 20_2F!)
    mg_furn.quad((-0.76, -2.10, z0 + 1.25), (-0.76, -0.90, z0 + 1.25), (-0.76, -0.90, z0 + 2.05), (-0.76, -2.10, z0 + 2.05), M["MC_Tex_DutiesBoard"])

    # --- 'THE TEA' (5-Person SW Front Study Room, 22_2F, 23_2F, 24_2F!) ---
    mg_furn.box(-4.20, -0.60, -7.80, -4.85, z0 + 0.004, z0 + 0.022, M["MC_Rug_Cream"])
    # Sage-green 3-seat sofa centered beneath paired tall South windows (22_2F!)
    add_sofa(mg_furn, M, -2.20, -8.10, z0, length=2.05, depth=0.86, yaw_deg=0.0,
             mat=M["MC_Fabric_SageSofa"], pillow_mat=M["MC_Fabric_Navy"])
    # Antique dark steamer-trunk coffee table
    mg_furn.box(-2.65, -1.75, -6.75, -6.20, z0 + 0.024, z0 + 0.48, M["MC_Walnut_Dark"])
    mg_furn.box(-2.66, -1.74, -6.76, -6.19, z0 + 0.34, z0 + 0.37, M["MC_Brass"])
    # Cube-organizer storage wall along East wall (verticals strictly between shelves -> 0 SAT!)
    for sz in (0.04, 0.42, 0.80, 1.18, 1.56, 1.94):
        mg_furn.box(-0.02, 0.44, -7.80, -4.60, z0 + sz, z0 + sz + 0.026, M["MC_Cabinet_White"])
    for sy in (-7.80, -7.00, -6.20, -5.40, -4.60):
        for sz in (0.04, 0.42, 0.80, 1.18, 1.56):
            mg_furn.box(0.00, 0.42, sy - 0.015, sy + 0.015, z0 + sz + 0.030, z0 + sz + 0.376, M["MC_Cabinet_White"])
    # Storage bins alternating blush & charcoal inside cube wall
    for ri in range(5):
        for ci in range(4):
            bm = M["MC_Fabric_Blush"] if (ri + ci) % 2 == 0 else M["MC_Tile_Slate"]
            cy = -7.40 + ci * 0.80
            cz = z0 + 0.08 + ri * 0.38
            mg_furn.box(0.02, 0.40, cy - 0.32, cy + 0.32, cz, cz + 0.30, bm)
    # Study desks along West wall + white radiator + mini-fridge
    add_desk(mg_furn, M, -4.85, -6.80, z0, w=1.25, d=0.60, yaw_deg=90.0)
    add_swivel_chair(mg_furn, M, -4.20, -6.80, z0, yaw_deg=180.0, seat_mat=M["MC_Fabric_Blush"])
    add_desk(mg_furn, M, -4.85, -5.10, z0, w=1.25, d=0.60, yaw_deg=90.0)
    add_swivel_chair(mg_furn, M, -4.20, -5.10, z0, yaw_deg=180.0, seat_mat=M["MC_Fabric_SageSofa"])
    mg_furn.box(-5.15, -4.60, -8.05, -7.52, z0 + 0.01, z0 + 0.92, M["MC_Cabinet_White"])  # mini-fridge
    add_radiator(mg_furn, M, -0.35, -8.55, z0, length=0.85, along_x=True)

    # --- 'THE YEEHAW ROOM' (2-Person SE Gable Study Room, 17_2F, 18_2F!) ---
    mg_furn.box(1.42, 2.65, -8.10, -5.20, z0 + 0.008, z0 + 0.024, M["MC_Rug_Navy"])
    add_desk(mg_furn, M, 0.95, -7.80, z0, w=1.18, d=0.58, yaw_deg=90.0)
    add_swivel_chair(mg_furn, M, 1.56, -7.80, z0, yaw_deg=180.0, seat_mat=M["MC_Fabric_Beige"])
    add_desk(mg_furn, M, 0.95, -5.40, z0, w=1.18, d=0.58, yaw_deg=90.0)
    add_dining_chair(mg_furn, M, 1.56, -5.40, z0, yaw_deg=180.0, frame_mat=m_oak, seat_mat=M["MC_Fabric_Beige"])
    # Tall honey-oak 5-drawer dresser between the two desks (17_2F!)
    mg_furn.box(0.62, 1.24, -7.00, -6.15, z0 + 0.01, z0 + 1.24, m_oak)
    # Iron-frame daybed with cream quilt on East wall (17_2F!)
    add_bed(mg_furn, M, 3.18, -6.80, z0, w=1.00, length=1.96, yaw_deg=0.0, quilt_mat=M["MC_Fabric_Beige"], frame_mat=M["MC_Iron_Black"])
    add_radiator(mg_furn, M, 2.38, -8.98, z0, length=0.85, along_x=True)

    # --- 'THE BURROW', 'THE BOXCAR' & 'THE PINK ROOM' ---
    # The Burrow (West mid: X = -5.20..-0.95, Y = -3.80..+2.10)
    mg_furn.box(-4.20, -1.50, -2.50, 0.80, z0 + 0.004, z0 + 0.022, M["MC_Rug_Cream"])
    add_desk(mg_furn, M, -4.85, -2.40, z0, w=1.20, d=0.60, yaw_deg=90.0)
    add_swivel_chair(mg_furn, M, -4.20, -2.40, z0, yaw_deg=180.0)
    add_desk(mg_furn, M, -4.85, 0.40, z0, w=1.20, d=0.60, yaw_deg=90.0)
    add_swivel_chair(mg_furn, M, -4.20, 0.40, z0, yaw_deg=180.0, seat_mat=M["MC_Fabric_Teal"])
    add_sofa(mg_furn, M, -2.50, -3.25, z0, length=1.80, depth=0.82, yaw_deg=180.0, mat=M["MC_Fabric_Beige"])
    # The Boxcar (NW: X = -5.20..+0.20, Y = 2.35..8.00)
    add_desk(mg_furn, M, -4.85, 4.50, z0, w=1.20, d=0.60, yaw_deg=90.0)
    add_swivel_chair(mg_furn, M, -4.20, 4.50, z0, yaw_deg=180.0)
    add_desk(mg_furn, M, -4.85, 6.60, z0, w=1.20, d=0.60, yaw_deg=90.0)
    add_swivel_chair(mg_furn, M, -4.20, 6.60, z0, yaw_deg=180.0, seat_mat=M["MC_Fabric_Blush"])
    add_sofa(mg_furn, M, -1.80, 7.20, z0, length=1.90, depth=0.84, yaw_deg=180.0, mat=M["MC_Fabric_Navy"])
    # The Pink Room (NE: X = +0.42..+5.10, Y = 2.35..8.00)
    add_desk(mg_furn, M, 4.65, 4.50, z0, w=1.20, d=0.60, yaw_deg=-90.0)
    add_swivel_chair(mg_furn, M, 4.00, 4.50, z0, yaw_deg=0.0, seat_mat=M["MC_Fabric_Blush"])
    add_desk(mg_furn, M, 4.65, 6.60, z0, w=1.20, d=0.60, yaw_deg=-90.0)
    add_swivel_chair(mg_furn, M, 4.00, 6.60, z0, yaw_deg=0.0, seat_mat=M["MC_Fabric_Beige"])
    add_sofa(mg_furn, M, 2.25, 7.20, z0, length=1.85, depth=0.84, yaw_deg=180.0, mat=M["MC_Fabric_Blush"])

    # --- 2F COMMUNITY BATHROOM (2 Showers, 3 Charcoal Stalls, Double Vanity, seated cleanly atop z0+0.018 slate!) ---
    zb2 = z0 + 0.020
    for sy0, sy1 in ((-2.85, -1.72), (-1.62, -0.49)):
        mg_arch.box(4.95, 6.04, sy0, sy1, zb2, z0 + 0.14, M["MC_Porcelain"])
        mg_arch.box(4.95, 6.04, sy1, sy1 + 0.10, zb2, z0 + 2.22, M["MC_Wall_Cream"])
        mg_furn.cyl((4.98, sy0 + 0.04, z0 + 2.08), (4.98, sy1 - 0.04, z0 + 2.08), 0.014, M["MC_Stainless"], segs=8)
        mg_furn.box(4.96, 5.00, sy0 + 0.06, sy1 - 0.06, z0 + 0.16, z0 + 2.06, M["MC_Shower_Curtain"])
        mg_furn.box(4.54, 4.90, sy0 + 0.16, sy1 - 0.16, z0 + 0.026, z0 + 0.038, M["MC_Iron_Black"])  # bath mat clear of stall pilasters
    # 3 dark charcoal/navy toilet stalls along West/South side (X = 3.26..4.45, Y = -2.85..-0.15)
    for k in range(3):
        ty = -2.40 + k * 0.90
        add_toilet(mg_furn, M, 3.62, ty, zb2, yaw_deg=-90.0)
        mg_furn.box(3.30, 4.46, ty + 0.42, ty + 0.46, z0 + 0.30, z0 + 1.85, M["MC_Stall_Navy"])
        # Floor-anchored front pilasters + overhead headrail
        mg_furn.box(4.42, 4.48, ty + 0.38, ty + 0.50, zb2, z0 + 2.08, M["MC_Stall_Navy"])
        # Middle stall door swung ajar revealing toilet!
        if k == 1:
            mg_furn.box_rot((4.18, ty + 0.08, z0 + 1.08), (0.036, 0.72, 1.50), (0, 0, math.radians(-58)), M["MC_Stall_Navy"])
        else:
            mg_furn.box(4.43, 4.47, ty - 0.36, ty + 0.36, z0 + 0.32, z0 + 1.82, M["MC_Stall_Navy"])
    mg_furn.box(4.42, 4.48, -2.85, 0.35, z0 + 2.085, z0 + 2.14, M["MC_Stainless"])
    # Double-sink vanity along North wall of 2F Bath (X = 3.95..5.95, Y = 2.45..3.10)
    mg_furn.box(4.00, 5.95, 2.50, 3.12, zb2, z0 + 0.80, M["MC_Cabinet_White"])
    for sx in (4.55, 5.45):
        add_hollow_sink(mg_furn, M, sx, 2.82, z0 + 0.014, w=0.56, d=0.46, yaw_deg=180.0, pedestal=False)
    mg_furn.box(4.15, 5.85, 3.09, 3.12, z0 + 1.12, z0 + 1.98, M["MC_Mirror"])
    mg_furn.box(4.45, 5.55, 3.04, 3.12, z0 + 2.04, z0 + 2.14, M["MC_Fixture_Glow"])

    # --- 2F Physical Ceiling Luminaires + Paired Invisible Native Cycles AREA Lights ---
    add_ceiling_fan(mg_arch, M, -2.20, -6.30, z1)
    add_native_light(col, root, "LT_2F_Tea", (-2.20, -6.30, z1 - 0.44), 165.0, 1.6, 1.6)
    add_ceiling_fan(mg_arch, M, 2.25, -6.50, z1)
    add_native_light(col, root, "LT_2F_Yeehaw", (2.25, -6.50, z1 - 0.44), 145.0, 1.4, 1.4)
    add_dome_light(mg_arch, M, -3.00, -0.80, z1)
    add_native_light(col, root, "LT_2F_Burrow", (-3.00, -0.80, z1 - 0.16), 145.0, 1.4, 1.6)
    add_dome_light(mg_arch, M, -2.50, 5.20, z1)
    add_native_light(col, root, "LT_2F_Boxcar", (-2.50, 5.20, z1 - 0.16), 145.0, 1.4, 1.6)
    add_dome_light(mg_arch, M, 2.60, 5.20, z1)
    add_native_light(col, root, "LT_2F_PinkRoom", (2.60, 5.20, z1 - 0.16), 145.0, 1.4, 1.6)
    add_dome_light(mg_arch, M, 0.25, -1.20, z1)
    add_native_light(col, root, "LT_2F_Hall", (0.25, -1.20, z1 - 0.16), 115.0, 1.0, 1.8)
    add_linear_fixture(mg_arch, M, 4.70, -0.20, z1, length=1.50, along_x=False)
    add_native_light(col, root, "LT_2F_BathS", (4.70, -0.20, z1 - 0.10), 135.0, 1.2, 1.6)
    add_linear_fixture(mg_arch, M, 4.70, 1.80, z1, length=1.20, along_x=False)
    add_native_light(col, root, "LT_2F_BathN", (4.70, 1.80, z1 - 0.10), 120.0, 1.0, 1.2)


# ---------------------------------------------------------------------------
# LEVEL 3: ATTIC COLD AIR DORM (CAD) (28_CAD & 29_CAD!)
# Midnight-Navy Beadboard Sloped Rafters, Collar-Tie Ceiling & Plank Floor,
# Central White-Baluster Stair Guardrail, Dorm Beds + 3 Bunk Beds, Box Fans & EXIT Sign!
# ---------------------------------------------------------------------------
def build_third_floor_cad(mg_arch: MeshGroup, mg_furn: MeshGroup, M, col, root):
    z0, z_clg = Z_F3, Z_F3_CLG
    m_nv = M["MC_CAD_Navy"]
    m_wh = M["MC_Trim_White"]

    # 3F CAD floor + full 2F East-wing & NE-wing flat white ceiling sealing 2F Bath & Pink Room 100% airtight!
    add_floor_with_cutout(mg_arch, Z_F2_CLG, z0, m_nv, M["MC_Ceiling_White"],
                          hole=(0.52, 1.58, -3.60, 0.30), include_east_wing=True, include_se_bay=True)
    # Midnight-navy beadboard collar-tie ceiling & knee walls (strictly inside roof rafters X=-2.40..+0.90 -> ZERO roof poke-through!)
    mg_arch.box(-2.40, 0.90, -4.85, 8.08, z_clg, z_clg + 0.08, m_nv)
    mg_arch.box(-4.05, -3.90, -4.60, 8.08, z0 + 0.008, z0 + 1.38, m_nv)
    mg_arch.box(2.35, 2.50, -3.40, 8.08, z0 + 0.008, z0 + 1.38, m_nv)
    # Brick chimney chase rising cleanly through CAD (X=-0.75, Y=-4.85)
    mg_arch.box(-1.12, -0.38, -5.25, -4.45, z0, z_clg + 0.05, m_nv)

    # Iconic White-Baluster Stairwell Guardrail right in the center of the CAD (28_CAD & 29_CAD!)
    # Posts proud (0.11 m) and rails terminate cleanly at post faces (10 mm step -> 0 SAT!)
    for px, py in ((0.50, -3.64), (1.60, -3.64), (0.50, 0.30), (1.60, 0.30)):
        mg_arch.box(px - 0.055, px + 0.055, py - 0.055, py + 0.055, z0 + 0.008, z0 + 1.02, m_wh)
    for (x0, x1, y0, y1) in (
        (0.465, 0.535, -3.580, 0.240),
        (1.565, 1.635, -3.580, 0.240),
        (0.560, 1.540, -3.675, -3.605),
    ):
        mg_arch.box(x0, x1, y0, y1, z0 + 0.90, z0 + 0.96, m_wh)
        mg_arch.box(x0, x1, y0, y1, z0 + 0.06, z0 + 0.12, m_wh)
    by = -3.46
    while by < 0.20:
        mg_arch.box(0.486, 0.514, by - 0.014, by + 0.014, z0 + 0.128, z0 + 0.892, m_wh)
        mg_arch.box(1.586, 1.614, by - 0.014, by + 0.014, z0 + 0.128, z0 + 0.892, m_wh)
        by += 0.14
    bx = 0.66
    while bx < 1.48:
        mg_arch.box(bx - 0.014, bx + 0.014, -3.654, -3.626, z0 + 0.128, z0 + 0.892, m_wh)
        bx += 0.14

    # Single Dorm Beds & 3 Sets of Bunk Beds along both sloped eaves (28_CAD & 29_CAD!)
    quilts = [M["MC_Fabric_Teal"], M["MC_Fabric_Blush"], M["MC_Fabric_Beige"], M["MC_Fabric_SageSofa"], M["MC_Fabric_Navy"]]
    # West eave row: 5 single beds + 1 bunk bed
    for i, by in enumerate((-2.80, -1.20, 0.40, 2.00, 3.60, 5.40)):
        add_bed(mg_furn, M, -2.75, by, z0, w=0.96, length=1.95, yaw_deg=-90.0,
                quilt_mat=quilts[i % len(quilts)], frame_mat=m_wh if i % 2 == 0 else M["MC_Oak_Victorian"],
                is_bunk=(i == 5))
    # East eave row (North of stairwell): 2 bunk beds + 1 single bed (shifted West to X=0.78 -> posts strictly below roof!)
    for i, by in enumerate((1.55, 3.40, 5.25)):
        add_bed(mg_furn, M, 0.78, by, z0, w=0.96, length=1.95, yaw_deg=90.0,
                quilt_mat=quilts[(i + 2) % len(quilts)], frame_mat=M["MC_Oak_Victorian"],
                is_bunk=(i < 2))
    # Pedestal standing cooling fans in CAD aisle (28_CAD & 29_CAD!)
    for fx, fy in ((-1.35, -0.40), (-1.35, 2.80), (0.05, 4.20)):
        mg_furn.cyl((fx, fy, z0 + 0.005), (fx, fy, z0 + 0.04), 0.18, m_wh, segs=12)
        mg_furn.cyl((fx, fy, z0 + 0.04), (fx, fy, z0 + 0.95), 0.016, M["MC_Stainless"], segs=8)
        mg_furn.cyl((fx, fy - 0.06, z0 + 1.02), (fx, fy + 0.06, z0 + 1.02), 0.21, m_wh, segs=14)
    # Glowing red EXIT sign over North rear CAD fire-escape doorway (28_CAD!; 45 mm clear of North CAD gable -> 0 SAT!)
    mg_furn.box(-1.18, -0.32, 8.42, 8.50, z0 + 2.06, z0 + 2.30, M["MC_Iron_Black"])
    mg_furn.quad((-1.14, 8.41, z0 + 2.09), (-0.36, 8.41, z0 + 2.09), (-0.36, 8.41, z0 + 2.27), (-1.14, 8.41, z0 + 2.27), M["MC_Tex_ExitSign"])

    # CAD Flush Ceiling Globe Lights + Paired Invisible Native Cycles AREA Lights
    for ly in (-2.0, 1.5, 5.0):
        add_dome_light(mg_arch, M, -0.75, ly, z_clg, radius=0.14)
        add_native_light(col, root, f"LT_3F_CAD_{ly:.0f}", (-0.75, ly, z_clg - 0.18), 145.0, 1.4, 2.2)


# ---------------------------------------------------------------------------
# MAIN BUILDER: Assemble Exact 12-Vertex GIS Envelope + All 4 Levels
# ---------------------------------------------------------------------------
def main():
    ring, origin = load_gis_ring()
    n = len(ring)
    signed_a = sum(ring[i][0] * ring[(i + 1) % n][1] - ring[(i + 1) % n][0] * ring[i][1] for i in range(n))
    inward_sign = 1.0 if signed_a > 0 else -1.0

    # Clean empty Blender scene matching manifest contract
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.name = SCENE_NAME
    col = bpy.data.collections.new(COLL_NAME)
    scene.collection.children.link(col)
    root = bpy.data.objects.new(ROOT_NAME, None)
    root.empty_display_type = "PLAIN_AXES"
    root.empty_display_size = 1.0
    col.objects.link(root)

    # Preserve manifest & placement metadata
    root["building_id"] = ASSET_ID
    root["source_feature_id"] = 822
    root["coordinate_frame"] = "Local XY meters east/north; centroid of official FID 822 polygon is placement origin"
    root["placement_origin_xy_m"] = [round(origin[0], 6), round(origin[1], 6)]
    col["building_id"] = ASSET_ID
    col["local_coordinates"] = True
    col["placement_origin_xy_m"] = [round(origin[0], 6), round(origin[1], 6)]

    M = make_materials()

    # Semantic MeshGroups (portable procedural PBR, zero SAT!)
    mg_found = MeshGroup("MC_Foundation_Shell")
    mg_siding = MeshGroup("MC_Exterior_Siding")
    mg_inwall = MeshGroup("MC_Interior_Perimeter_Walls")
    mg_trim = MeshGroup("MC_Exterior_Trim_Windows")
    mg_shutter = MeshGroup("MC_Burgundy_Shutters")
    mg_glass = MeshGroup("MC_Exterior_Glazing")
    mg_roof = MeshGroup("MC_Roof_And_Chimney")
    mg_deck = MeshGroup("MC_Front_Deck_And_Porch")
    mg_site = MeshGroup("MC_Site_Boulder_And_Garden")
    mg_int_arch = MeshGroup("MC_Interior_Architecture")
    mg_int_furn = MeshGroup("MC_Interior_Furnishings")

    # 1. Closed mitered foundation prism matching exact 12 GIS vertices at Z=0!
    build_mitered_foundation(mg_found, ring, Z_BSM_BOT, 0.680, 0.25, M["MC_Foundation"], M["MC_Brick_WhitePaint"])

    # 2. Exact Fenestration Schedule per GIS Edge (edge i = ring[i] -> ring[(i+1)%12])
    # Reminder of edge indices from our FID 822 audit:
    #   Edge 0: V00(-5.54,+8.39) -> V01(+5.46,+8.80) [North rear wall, len=11.01m]
    #   Edge 1: V01(+5.46,+8.80) -> V02(+5.45,+3.45) [NE kitchen east wall, len=5.35m]
    #   Edge 2: V02(+5.45,+3.45) -> V03(+6.37,+3.45) [East bumpout N jog, len=0.92m]
    #   Edge 3: V03(+6.37,+3.45) -> V04(+6.36,-3.26) [East mid bumpout wall, len=6.71m]
    #   Edge 4: V04(+6.36,-3.26) -> V05(+4.08,-3.26) [SE porch back wall, len=2.28m]
    #   Edge 5: V05(+4.08,-3.26) -> V06(+4.07,-9.49) [SE porch inner wall — FRONT ENTRY DOOR!, len=6.23m]
    #   Edge 6: V06(+4.07,-9.49) -> V07(+0.69,-9.44) [South SE projecting gable — HERO RIGHT!, len=3.38m]
    #   Edge 7: V07(+0.69,-9.44) -> V08(+0.39,-9.04) [South jog diagonal, len=0.50m]
    #   Edge 8: V08(+0.39,-9.04) -> V09(-4.04,-9.03) [South SW main facade — HERO LEFT!, len=4.43m]
    #   Edge 9: V09(-4.04,-9.03) -> V10(-4.09,-8.46) [SW notch E, len=0.57m]
    #   Edge 10: V10(-4.09,-8.46) -> V11(-5.58,-8.46) [SW notch S, len=1.49m]
    #   Edge 11: V11(-5.58,-8.46) -> V00(-5.54,+8.39) [West Chauncey Ave wall, len=16.85m]

    # Window/Door specs per edge: list of dicts
    # type='win' or 'door', s (m along edge), w, z0, z1, shutters, oak_inside
    EDGE_OPENINGS = {
        # North rear kitchen & 2F rooms (Edge 0, len=11.01m, West->East)
        0: [
            {"type": "win", "s": 2.45, "w": 1.05, "z0": 1.65, "z1": 3.10, "shutters": False, "oak": False},
            {"type": "win", "s": 4.20, "w": 1.05, "z0": 1.65, "z1": 3.10, "shutters": False, "oak": False},
            {"type": "door", "s": 7.60, "w": 0.96, "z0": Z_F1, "z1": Z_F1 + 2.15},  # Kitchen backdoor to 5-car lot!
            {"type": "win", "s": 2.60, "w": 1.00, "z0": 4.75, "z1": 6.15, "shutters": True, "oak": False},
            {"type": "win", "s": 7.60, "w": 1.00, "z0": 4.75, "z1": 6.15, "shutters": True, "oak": False},
        ],
        # NE Kitchen East wall (Edge 1, len=5.35m, North->South)
        1: [
            {"type": "win", "s": 2.60, "w": 0.95, "z0": 1.70, "z1": 3.05, "shutters": False, "oak": False},
            {"type": "win", "s": 2.60, "w": 0.95, "z0": 4.75, "z1": 6.15, "shutters": True, "oak": False},
        ],
        # East mid bumpout (Edge 3, len=6.71m, North->South: Guest Bed, Guest Bath, Office on 1F; 2F Bath)
        3: [
            {"type": "win", "s": 1.45, "w": 0.95, "z0": 1.50, "z1": 3.05, "shutters": True, "oak": True},
            {"type": "win", "s": 3.20, "w": 0.78, "z0": 1.65, "z1": 3.05, "shutters": False, "oak": False},
            {"type": "win", "s": 5.15, "w": 0.95, "z0": 1.50, "z1": 3.05, "shutters": True, "oak": True},
            {"type": "win", "s": 1.75, "w": 0.92, "z0": 4.75, "z1": 6.10, "shutters": True, "oak": False},
            {"type": "win", "s": 4.85, "w": 0.92, "z0": 4.75, "z1": 6.10, "shutters": True, "oak": False},
        ],
        # SE Porch Inner East Wall (Edge 5, len=6.23m, North->South: FRONT ENTRY DOOR into Foyer at s=4.70!)
        5: [
            {"type": "door", "s": 4.70, "w": 1.00, "z0": Z_F1, "z1": Z_F1 + 2.22},
            {"type": "win", "s": 2.15, "w": 0.95, "z0": 4.75, "z1": 6.15, "shutters": True, "oak": False},
        ],
        # South SE Projecting Cross-Gable — HERO FRONT RIGHT (Edge 6, len=3.38m, East->West, img-6426.jpg!)
        6: [
            {"type": "win", "s": 1.69, "w": 1.05, "z0": 1.45, "z1": 3.18, "shutters": True, "oak": True},
            {"type": "win", "s": 1.69, "w": 1.05, "z0": 4.65, "z1": 6.22, "shutters": True, "oak": False},
        ],
        # South SW Main Facade — HERO FRONT LEFT (Edge 8, len=4.43m, East->West, img-6426.jpg!)
        # 1F: 1 large window w/ burgundy shutters; 2F: PAIRED tall narrow windows EACH w/ burgundy shutters!
        8: [
            {"type": "win", "s": 2.35, "w": 1.32, "z0": 1.45, "z1": 3.18, "shutters": True, "oak": True},
            {"type": "win", "s": 1.32, "w": 0.72, "z0": 4.68, "z1": 6.22, "shutters": True, "shutter_w": 0.34, "oak": False},
            {"type": "win", "s": 3.12, "w": 0.72, "z0": 4.68, "z1": 6.22, "shutters": True, "shutter_w": 0.34, "oak": False},
        ],
        # West Chauncey Ave Elevation (Edge 11, len=16.85m, South->North: Living, Bay Opening, Kitchen, 2F Rooms!)
        11: [
            {"type": "win", "s": 2.25, "w": 1.05, "z0": 1.45, "z1": 3.18, "shutters": True, "oak": True},
            # Open interior archway into the 1F West Dining Bay Window (Y = -2.60..-0.60 -> s = 5.86..7.86)!
            {"type": "bay_open", "s": 6.86, "w": 2.00, "z0": Z_F1, "z1": Z_F1_CLG - 0.12},
            {"type": "win", "s": 11.20, "w": 1.05, "z0": 1.65, "z1": 3.10, "shutters": False, "oak": False},
            {"type": "win", "s": 14.30, "w": 1.05, "z0": 1.65, "z1": 3.10, "shutters": False, "oak": False},
            # 2F West shuttered windows (paired under West front gable + mid & north rooms, img-6426 & img-8619!)
            {"type": "win", "s": 1.95, "w": 0.90, "z0": 4.68, "z1": 6.20, "shutters": True, "oak": False},
            {"type": "win", "s": 4.55, "w": 0.90, "z0": 4.68, "z1": 6.20, "shutters": True, "oak": False},
            {"type": "win", "s": 8.60, "w": 0.96, "z0": 4.72, "z1": 6.18, "shutters": True, "oak": False},
            {"type": "win", "s": 13.80, "w": 0.96, "z0": 4.72, "z1": 6.18, "shutters": True, "oak": False},
        ],
    }

    # Inner room-colored drywall leaf built on EXACT mitered inner ring (offset_in=0.155 -> ZERO exposed white siding at ANY inside corner!)
    in_ring = offset_ring_inward(ring, 0.155)
    for i in range(n):
        p0, p1 = ring[i], ring[(i + 1) % n]
        dx, dy = p1[0] - p0[0], p1[1] - p0[1]
        L = math.hypot(dx, dy)
        is_ns = abs(dy) > abs(dx)
        ops_spec = EDGE_OPENINGS.get(i, [])
        cut_ops = [(op["s"] - op["w"] * 0.5, op["s"] + op["w"] * 0.5, op["z0"], op["z1"]) for op in ops_spec]

        # Trim ends cleanly on long N-S edges; on Edge 9 trim start 0.132 m so it never overlaps Edge 8!
        trim_s = 0.132 if (is_ns and L > 0.8) or i == 9 else 0.0
        trim_e = 0.132 if (is_ns and L > 0.8) else 0.0
        tx, ty = dx / L, dy / L
        ep0 = (p0[0] + tx * trim_s, p0[1] + ty * trim_s)
        ep1 = (p1[0] - tx * trim_e, p1[1] - ty * trim_e)
        adj_ops = [(a - trim_s, b - trim_s, z0_, z1_) for a, b, z0_, z1_ in cut_ops]

        # Outer white clapboard siding leaf (short jog edges 7 & 9 offset +0.008 m in Z to prevent 0-mm top/bottom cap SAT!)
        z_s0 = 0.698 if i in (7, 9) else 0.688
        z_s1 = Z_EAVE - 0.010 if i in (7, 9) else Z_EAVE
        mg_siding.wall_seg(ep0, ep1, z_s0, z_s1, 0.120, M["MC_Siding_White"],
                           openings=adj_ops, inward_sign=inward_sign, offset_in=0.0)

        # Mitered inner room drywall leaf (100% watertight at ALL 12 corners — both convex & concave!)
        ip0_raw, ip1_raw = in_ring[i], in_ring[(i + 1) % n]
        idx_, idy_ = ip1_raw[0] - ip0_raw[0], ip1_raw[1] - ip0_raw[1]
        iL = math.hypot(idx_, idy_)
        itx, ity = idx_ / max(iL, 1e-6), idy_ / max(iL, 1e-6)
        # Project original edge openings onto mitered inner edge
        s_shift = (ip0_raw[0] - p0[0]) * tx + (ip0_raw[1] - p0[1]) * ty
        # Trim N-S inner walls (and Edge 9 start) cleanly by 0.116 m -> zero corner SAT, zero exposed siding!
        itrim_s = 0.116 if ((is_ns and iL > 0.7) or i == 9) else 0.0
        itrim_e = 0.116 if (is_ns and iL > 0.7) else 0.0
        ip0 = (ip0_raw[0] + itx * itrim_s, ip0_raw[1] + ity * itrim_s)
        ip1 = (ip1_raw[0] - itx * itrim_e, ip1_raw[1] - ity * itrim_e)
        adj_in_ops = [(a - s_shift - itrim_s, b - s_shift - itrim_s, z0_, z1_) for a, b, z0_, z1_ in cut_ops]
        mat_in_1f = M["MC_Wall_Sage"] if i in (8, 9, 10) else (M["MC_Wall_KitchenGray"] if i in (0, 1) else M["MC_Wall_Cream"])
        mat_in_2f = M["MC_Wall_Lavender"] if i in (8, 9, 10) else (M["MC_Wall_BlueGray"] if i == 6 else M["MC_Wall_Cream"])
        # Slight Z stagger on short jog edges 7 & 9 so cap faces never collide with adjacent walls!
        zi1_0 = Z_F1 + (0.008 if i in (7, 9) else 0.0)
        zi1_1 = Z_F1_CLG - (0.008 if i in (7, 9) else 0.0)
        zi2_0 = Z_F2 + (0.008 if i in (7, 9) else 0.0)
        zi2_1 = Z_F2_CLG - (0.008 if i in (7, 9) else 0.0)
        if iL - itrim_s - itrim_e > 0.08:
            mg_inwall.wall_seg(ip0, ip1, zi1_0, zi1_1, 0.110, mat_in_1f,
                               openings=adj_in_ops, inward_sign=inward_sign, offset_in=0.0)
            mg_inwall.wall_seg(ip0, ip1, zi2_0, zi2_1, 0.110, mat_in_2f,
                               openings=adj_in_ops, inward_sign=inward_sign, offset_in=0.0)
            # Continuous interior perimeter baseboards (inset 0.13 m from corners & ±0.12 m clear of door casings -> 0 SAT!)
            bb_pad = 0.13
            if iL - itrim_s - itrim_e > 0.40:
                bp0 = (ip0[0] + itx * bb_pad, ip0[1] + ity * bb_pad)
                bp1 = (ip1[0] - itx * bb_pad, ip1[1] - ity * bb_pad)
                bb_cuts_1f = [(a - bb_pad - 0.12, b - bb_pad + 0.12, Z_F1, Z_F1 + 0.5) for a, b, za, zb in adj_in_ops if za < Z_F1 + 0.25]
                mg_inwall.wall_seg(bp0, bp1, Z_F1 + 0.020, Z_F1 + 0.155, 0.016, M["MC_Oak_Victorian"],
                                   openings=bb_cuts_1f, inward_sign=inward_sign, offset_in=0.118)
                mg_inwall.wall_seg(bp0, bp1, Z_F2 + 0.020, Z_F2 + 0.140, 0.016, M["MC_Trim_White"],
                                   openings=[], inward_sign=inward_sign, offset_in=0.118)

        # White exterior water-table drip band covering foundation-to-siding joint cleanly
        mg_trim.wall_seg(p0, p1, 0.640, 0.715, 0.025, M["MC_Trim_White"], inward_sign=inward_sign, offset_in=-0.032)

        # Populate all window & door assemblies along this edge
        for op in ops_spec:
            if op["type"] == "win":
                add_exterior_window(
                    mg_trim, mg_glass, mg_shutter, M, p0, p1,
                    op["s"], op["z0"], op["z1"], op["w"], inward_sign,
                    shutters=op.get("shutters", True),
                    shutter_w=op.get("shutter_w", 0.36),
                    oak_inside=op.get("oak", False),
                )
            elif op["type"] == "door":
                add_exterior_door(mg_trim, mg_glass, M, p0, p1, op["s"], op["z0"], op["z1"], op["w"], inward_sign)

    # White vertical Victorian corner trim boards at ALL outer house corners (cleanly below SW soffit -> 0 SAT!)
    for vx, vy in (ring[0], ring[1], ring[3], ring[4], ring[6], ring[7], ring[8], ring[9], ring[10], ring[11]):
        mg_trim.box(vx - 0.075, vx + 0.075, vy - 0.075, vy + 0.075, 0.720, Z_EAVE - 0.088, M["MC_Trim_White"])

    # 3. Cross-Gabled Victorian Roof, Brick Chimney, Gutters & Downspouts
    build_roof_and_chimney(mg_roof, mg_siding, mg_trim, mg_glass, M)

    # 4. SE Covered Entry Porch, West 1F Bay Window, Raised Front Deck, Swing, Picnic Table, Stone Border & Boulder!
    build_porch_deck_and_site(mg_siding, mg_deck, mg_glass, mg_site, M)

    # 5. Complete 4-Level Walkable Native-Lit Interiors!
    build_basement(mg_int_arch, mg_int_furn, M, col, root)
    build_first_floor(mg_int_arch, mg_int_furn, M, col, root)
    build_second_floor(mg_int_arch, mg_int_furn, M, col, root)
    build_third_floor_cad(mg_int_arch, mg_int_furn, M, col, root)

    # Finalize all 11 semantic procedural PBR meshes under AssetRoot_maclure_cooperative
    for mg in (
        mg_found, mg_siding, mg_inwall, mg_trim, mg_shutter,
        mg_glass, mg_roof, mg_deck, mg_site, mg_int_arch, mg_int_furn,
    ):
        mg.build(col, root)

    # Ensure zero cameras or presentation clutter; pack all images & save deliverable
    bpy.ops.file.pack_all()
    os.makedirs(os.path.dirname(OUT_BLEND), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(OUT_BLEND))
    print(f"Saved {OUT_BLEND} ({len(col.objects)} objects in {COLL_NAME})")


if __name__ == "__main__":
    main()
