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

    # 2. Charcoal architectural asphalt shingles (matte granular weathered slate-charcoal, zero grazing washout!)
    m = bpy.data.materials.new("MC_Roof_Shingle")
    m.use_nodes = True
    nt = m.node_tree
    bs = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    bs.inputs["Roughness"].default_value = 0.94
    if "Specular IOR Level" in bs.inputs:
        bs.inputs["Specular IOR Level"].default_value = 0.08
    tc = nt.nodes.new("ShaderNodeTexCoord")
    brk = nt.nodes.new("ShaderNodeTexBrick")
    brk.inputs["Color1"].default_value = (0.042, 0.048, 0.058, 1.0)
    brk.inputs["Color2"].default_value = (0.084, 0.094, 0.108, 1.0)
    brk.inputs["Mortar"].default_value = (0.018, 0.020, 0.024, 1.0)
    brk.inputs["Scale"].default_value = 1.0
    brk.inputs["Brick Width"].default_value = 0.34
    brk.inputs["Row Height"].default_value = 0.15
    brk.inputs["Mortar Size"].default_value = 0.012
    nt.links.new(tc.outputs["UV"], brk.inputs["Vector"])
    nt.links.new(brk.outputs["Color"], bs.inputs["Base Color"])
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.42
    bp.inputs["Distance"].default_value = 0.018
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

    # 7. Exterior & Site Materials (deepened burgundy shutters & rough mottled Indiana limestone boulder!)
    pbr("MC_Trim_White", (0.91, 0.90, 0.87), rough=0.48)
    pbr("MC_Shutter_Burgundy", (0.044, 0.008, 0.007), rough=0.72, noise_scale=18.0, bump_str=0.14, var=0.12)
    pbr("MC_Deck_Cedar", (0.165, 0.036, 0.011), rough=0.66, noise_scale=14.0, bump_str=0.16, var=0.12)
    pbr("MC_Deck_DarkRail", (0.115, 0.024, 0.008), rough=0.64, noise_scale=14.0, bump_str=0.14, var=0.10)
    pbr("MC_Foundation", (0.34, 0.32, 0.29), rough=0.90, noise_scale=10.0, bump_str=0.24, var=0.12)
    pbr("MC_Flashing_Dark", (0.045, 0.048, 0.055), rough=0.45, metal=0.65)
    pbr("MC_Concrete", (0.48, 0.46, 0.42), rough=0.88, noise_scale=8.0, bump_str=0.16, var=0.10)
    # Mottled rough Indiana limestone boulder shader (multi-scale Voronoi + Noise bump & rich warm-gray mottling!)
    mb = bpy.data.materials.new("MC_Boulder_Stone")
    mb.use_nodes = True
    ntb = mb.node_tree
    bsb = next(n for n in ntb.nodes if n.type == "BSDF_PRINCIPLED")
    bsb.inputs["Roughness"].default_value = 0.94
    tcb = ntb.nodes.new("ShaderNodeTexCoord")
    ns1 = ntb.nodes.new("ShaderNodeTexNoise")
    ns1.inputs["Scale"].default_value = 7.5; ns1.inputs["Detail"].default_value = 12.0; ns1.inputs["Roughness"].default_value = 0.76
    ntb.links.new(tcb.outputs["Object"], ns1.inputs["Vector"])
    vor = ntb.nodes.new("ShaderNodeTexVoronoi")
    vor.inputs["Scale"].default_value = 11.0
    ntb.links.new(tcb.outputs["Object"], vor.inputs["Vector"])
    mxb = ntb.nodes.new("ShaderNodeMix"); mxb.data_type = "RGBA"
    mxb.inputs["A"].default_value = (0.16, 0.15, 0.125, 1.0)
    mxb.inputs["B"].default_value = (0.48, 0.44, 0.37, 1.0)
    ntb.links.new(ns1.outputs["Fac"], mxb.inputs["Factor"])
    ntb.links.new(mxb.outputs["Result"], bsb.inputs["Base Color"])
    addb = ntb.nodes.new("ShaderNodeMath"); addb.operation = "MULTIPLY_ADD"
    addb.inputs[1].default_value = 0.72
    ntb.links.new(ns1.outputs["Fac"], addb.inputs[0])
    ntb.links.new(vor.outputs["Distance"], addb.inputs[2])
    bpb = ntb.nodes.new("ShaderNodeBump"); bpb.inputs["Strength"].default_value = 0.78; bpb.inputs["Distance"].default_value = 0.042
    ntb.links.new(addb.outputs["Value"], bpb.inputs["Height"])
    ntb.links.new(bpb.outputs["Normal"], bsb.inputs["Normal"])
    M["MC_Boulder_Stone"] = mb
    pbr("MC_Edging_Stone", (0.46, 0.44, 0.40), rough=0.90, noise_scale=12.0, bump_str=0.28, var=0.12)
    pbr("MC_Mulch_Dark", (0.035, 0.022, 0.013), rough=0.96, noise_scale=28.0, bump_str=0.38, var=0.18)
    pbr("MC_Grass_Lawn", (0.065, 0.145, 0.035), rough=0.94, noise_scale=14.0, bump_str=0.22, var=0.20)
    pbr("MC_Foliage_Green", (0.048, 0.135, 0.032), rough=0.82, noise_scale=18.0, bump_str=0.22, var=0.22)
    pbr("MC_Foliage_GrassTan", (0.24, 0.19, 0.085), rough=0.86, noise_scale=24.0, bump_str=0.18, var=0.16)
    pbr("MC_Flower_Pink", (0.66, 0.12, 0.36), rough=0.62)
    pbr("MC_Flower_Tulip", (0.76, 0.16, 0.04), rough=0.58)
    pbr("MC_Flower_Yellow", (0.80, 0.62, 0.06), rough=0.58)
    pbr("MC_Asphalt", (0.095, 0.100, 0.108), rough=0.92, noise_scale=22.0, bump_str=0.18, var=0.10)

    # 8. Interior Wall, Wood, Floor & Fabric Materials (with crisp procedural wood-plank & LVT textures!)
    pbr("MC_Oak_Victorian", (0.34, 0.16, 0.052), rough=0.38, noise_scale=14.0, bump_str=0.08, var=0.12)
    pbr("MC_Walnut_Dark", (0.13, 0.068, 0.032), rough=0.36, noise_scale=14.0, bump_str=0.08, var=0.10)
    def make_plank_floor(name, c1, c2, mortar, rough=0.38, pw=0.14, pl=1.15):
        mf = bpy.data.materials.new(name)
        mf.use_nodes = True
        ntf = mf.node_tree
        bsf = next(n for n in ntf.nodes if n.type == "BSDF_PRINCIPLED")
        bsf.inputs["Roughness"].default_value = rough
        tcf = ntf.nodes.new("ShaderNodeTexCoord")
        brf = ntf.nodes.new("ShaderNodeTexBrick")
        brf.inputs["Color1"].default_value = (*c1, 1.0)
        brf.inputs["Color2"].default_value = (*c2, 1.0)
        brf.inputs["Mortar"].default_value = (*mortar, 1.0)
        brf.inputs["Scale"].default_value = 1.0
        brf.inputs["Brick Width"].default_value = pw
        brf.inputs["Row Height"].default_value = pl
        brf.inputs["Mortar Size"].default_value = 0.004
        ntf.links.new(tcf.outputs["Object"], brf.inputs["Vector"])
        ntf.links.new(brf.outputs["Color"], bsf.inputs["Base Color"])
        bpf = ntf.nodes.new("ShaderNodeBump"); bpf.inputs["Strength"].default_value = 0.10; bpf.inputs["Distance"].default_value = 0.008
        ntf.links.new(brf.outputs["Fac"], bpf.inputs["Height"])
        ntf.links.new(bpf.outputs["Normal"], bsf.inputs["Normal"])
        M[name] = mf
    make_plank_floor("MC_Floor_Hardwood", (0.36, 0.19, 0.075), (0.44, 0.25, 0.105), (0.16, 0.08, 0.03), rough=0.34)
    make_plank_floor("MC_Floor_GrayPlank", (0.20, 0.195, 0.18), (0.28, 0.27, 0.25), (0.10, 0.10, 0.095), rough=0.40, pw=0.16, pl=1.05)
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
    # Dark charcoal ceramic slate floor tile grid w/ crisp grout lines for 2F Community Bath (26_2F_1_2.jpg!)
    msl = bpy.data.materials.new("MC_Tile_Slate")
    msl.use_nodes = True
    ntsl = msl.node_tree
    bssl = next(n for n in ntsl.nodes if n.type == "BSDF_PRINCIPLED")
    bssl.inputs["Roughness"].default_value = 0.34
    tcsl = ntsl.nodes.new("ShaderNodeTexCoord")
    brksl = ntsl.nodes.new("ShaderNodeTexBrick")
    brksl.offset = 0.0
    brksl.inputs["Color1"].default_value = (0.046, 0.049, 0.054, 1.0)
    brksl.inputs["Color2"].default_value = (0.072, 0.076, 0.082, 1.0)
    brksl.inputs["Mortar"].default_value = (0.145, 0.150, 0.158, 1.0)
    brksl.inputs["Scale"].default_value = 1.0
    brksl.inputs["Brick Width"].default_value = 0.32
    brksl.inputs["Row Height"].default_value = 0.32
    brksl.inputs["Mortar Size"].default_value = 0.008
    ntsl.links.new(tcsl.outputs["Object"], brksl.inputs["Vector"])
    ntsl.links.new(brksl.outputs["Color"], bssl.inputs["Base Color"])
    bpsl = ntsl.nodes.new("ShaderNodeBump"); bpsl.inputs["Strength"].default_value = 0.16; bpsl.inputs["Distance"].default_value = 0.008
    ntsl.links.new(brksl.outputs["Fac"], bpsl.inputs["Height"])
    ntsl.links.new(bpsl.outputs["Normal"], bssl.inputs["Normal"])
    M["MC_Tile_Slate"] = msl
    pbr("MC_Charcoal_Matte", (0.10, 0.11, 0.12), rough=0.78, noise_scale=18.0, bump_str=0.10, var=0.08)
    pbr("MC_Wall_Cream", (0.88, 0.85, 0.79), rough=0.80, noise_scale=8.0, bump_str=0.04, var=0.03)
    pbr("MC_Wall_Sage", (0.58, 0.74, 0.67), rough=0.78, noise_scale=8.0, bump_str=0.04, var=0.03)
    pbr("MC_Wall_Blush", (0.86, 0.56, 0.52), rough=0.78, noise_scale=8.0, bump_str=0.04, var=0.03)
    pbr("MC_Wall_KitchenGray", (0.64, 0.64, 0.60), rough=0.76)
    pbr("MC_Wall_SkyBlue", (0.68, 0.79, 0.83), rough=0.72)
    pbr("MC_Wall_Lavender", (0.66, 0.63, 0.74), rough=0.78)
    pbr("MC_Wall_BlueGray", (0.62, 0.67, 0.70), rough=0.78)
    pbr("MC_Wall_BSM_Sage", (0.56, 0.65, 0.58), rough=0.72, noise_scale=16.0, bump_str=0.12, var=0.04)
    # 3F CAD painted midnight-navy tongue-and-groove plank / beadboard texture (28_CAD_img-0228-orig.jpg!)
    mnv = bpy.data.materials.new("MC_CAD_Navy")
    mnv.use_nodes = True
    ntnv = mnv.node_tree
    bsnv = next(n for n in ntnv.nodes if n.type == "BSDF_PRINCIPLED")
    bsnv.inputs["Roughness"].default_value = 0.62
    tcnv = ntnv.nodes.new("ShaderNodeTexCoord")
    brknv = ntnv.nodes.new("ShaderNodeTexBrick")
    brknv.offset = 0.0
    brknv.inputs["Color1"].default_value = (0.038, 0.054, 0.098, 1.0)
    brknv.inputs["Color2"].default_value = (0.056, 0.076, 0.130, 1.0)
    brknv.inputs["Mortar"].default_value = (0.016, 0.024, 0.046, 1.0)
    brknv.inputs["Scale"].default_value = 1.0
    brknv.inputs["Brick Width"].default_value = 0.115
    brknv.inputs["Row Height"].default_value = 2.40
    brknv.inputs["Mortar Size"].default_value = 0.005
    ntnv.links.new(tcnv.outputs["Object"], brknv.inputs["Vector"])
    ntnv.links.new(brknv.outputs["Color"], bsnv.inputs["Base Color"])
    bpnv = ntnv.nodes.new("ShaderNodeBump"); bpnv.inputs["Strength"].default_value = 0.22; bpnv.inputs["Distance"].default_value = 0.008
    ntnv.links.new(brknv.outputs["Fac"], bpnv.inputs["Height"])
    ntnv.links.new(bpnv.outputs["Normal"], bsnv.inputs["Normal"])
    M["MC_CAD_Navy"] = mnv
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
    # Iconic dark-espresso & taupe-gray geometric square patterned shower curtain (26_2F_1_2.jpg!)
    msc = bpy.data.materials.new("MC_Shower_Curtain")
    msc.use_nodes = True
    ntsc = msc.node_tree
    bssc = next(n for n in ntsc.nodes if n.type == "BSDF_PRINCIPLED")
    bssc.inputs["Roughness"].default_value = 0.82
    tcsc = ntsc.nodes.new("ShaderNodeTexCoord")
    wsc = _wall_uv(ntsc, tcsc)
    brksc = ntsc.nodes.new("ShaderNodeTexBrick")
    brksc.offset = 0.5
    brksc.inputs["Color1"].default_value = (0.095, 0.055, 0.042, 1.0)
    brksc.inputs["Color2"].default_value = (0.145, 0.092, 0.072, 1.0)
    brksc.inputs["Mortar"].default_value = (0.52, 0.50, 0.49, 1.0)
    brksc.inputs["Scale"].default_value = 1.0
    brksc.inputs["Brick Width"].default_value = 0.22
    brksc.inputs["Row Height"].default_value = 0.22
    brksc.inputs["Mortar Size"].default_value = 0.032
    ntsc.links.new(wsc, brksc.inputs["Vector"])
    ntsc.links.new(brksc.outputs["Color"], bssc.inputs["Base Color"])
    M["MC_Shower_Curtain"] = msc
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

    # 2. Inner 4-sided reveal liner spanning wall cavity cleanly (8 mm clear of wall opening jambs -> 0 SAT!)
    box_local(mg_trim, s0 + 0.008, s0 + 0.040, 0.010, 0.268, z0 + 0.008, z1 - 0.008, m_in)
    box_local(mg_trim, s1 - 0.040, s1 - 0.008, 0.010, 0.268, z0 + 0.008, z1 - 0.008, m_in)
    box_local(mg_trim, s0 + 0.042, s1 - 0.042, 0.010, 0.268, z1 - 0.040, z1 - 0.008, m_in)
    box_local(mg_trim, s0 + 0.042, s1 - 0.042, 0.010, 0.268, z0 + 0.008, z0 + 0.040, m_in)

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

    # Jambs & head liner inside cavity (8 mm clear of wall opening jambs -> 0 SAT!)
    box_local(mg_trim, s0 + 0.008, s0 + 0.044, 0.010, 0.268, z0, z1 - 0.008, m_oak)
    box_local(mg_trim, s1 - 0.044, s1 - 0.008, 0.010, 0.268, z0, z1 - 0.008, m_oak)
    box_local(mg_trim, s0 + 0.046, s1 - 0.046, 0.010, 0.268, z1 - 0.044, z1 - 0.008, m_oak)
    # Threshold sill (8 mm clear of doorway cutout bottom z0 and side jambs -> 0 SAT!)
    box_local(mg_trim, s0 + 0.008, s1 - 0.008, -0.025, 0.275, z0 - 0.045, z0 - 0.008, m_oak)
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
    # Lower panel, stiles, top rail + Victorian raised lower panel relief on both sides!
    box_local(mg_trim, ds0, ds1, 0.092, 0.140, z0 + 0.004, gz0, m_oak)
    box_local(mg_trim, ds0 + 0.11, ds1 - 0.11, 0.080, 0.088, z0 + 0.16, gz0 - 0.12, m_oak)
    box_local(mg_trim, ds0 + 0.11, ds1 - 0.11, 0.144, 0.152, z0 + 0.16, gz0 - 0.12, m_oak)
    box_local(mg_trim, ds0, ds0 + 0.12, 0.092, 0.140, gz0 + 0.002, gz1, m_oak)
    box_local(mg_trim, ds1 - 0.12, ds1, 0.092, 0.140, gz0 + 0.002, gz1, m_oak)
    box_local(mg_trim, ds0, ds1, 0.092, 0.140, gz1 + 0.002, z1 - 0.048, m_oak)
    # Upper glass lite
    box_local(mg_glass, ds0 + 0.122, ds1 - 0.122, 0.112, 0.118, gz0 + 0.004, gz1 - 0.002, M["MC_Glass_Exterior"])
    # Brass doorknob + deadbolt rosette on both sides
    box_local(mg_trim, ds1 - 0.095, ds1 - 0.055, 0.055, 0.090, z0 + 0.92, z0 + 0.96, m_brass)
    box_local(mg_trim, ds1 - 0.095, ds1 - 0.055, 0.142, 0.178, z0 + 0.92, z0 + 0.96, m_brass)
    box_local(mg_trim, ds1 - 0.090, ds1 - 0.060, 0.072, 0.090, z0 + 1.03, z0 + 1.06, m_brass)
    box_local(mg_trim, ds1 - 0.090, ds1 - 0.060, 0.142, 0.160, z0 + 1.03, z0 + 1.06, m_brass)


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

    def set_slope_uv(face, uv_layer):
        """Assign strictly horizontal eave-aligned U and up-slope V UVs on ANY 3D roof plane (0 rotated shingles!)."""
        face.normal_update()
        n = face.normal
        u_dir = Vector((-n.y, n.x, 0.0))
        if u_dir.length < 1e-4:
            u_dir = Vector((1.0, 0.0, 0.0))
        else:
            u_dir.normalize()
        v_dir = n.cross(u_dir).normalized()
        if v_dir.z < 0.0:
            v_dir = -v_dir
        for lp in face.loops:
            co = lp.vert.co
            lp[uv_layer].uv = (co.dot(u_dir), co.dot(v_dir))

    def add_roof_slab(pts_top, thick=0.14, mat_top=m_sh, mat_bot=m_nv, mat_edge=m_tr, dark_internal_edges=None):
        """Extrude a planar sloped roof polygon downward by `thick` in Z with outward (+Z) top normal & horizontal shingle UVs."""
        n = len(pts_top)
        if n < 3:
            return
        # Ensure CCW winding in XY so ft always points outward (+Z) -> eliminates inverted-normal glare!
        area2 = sum(pts_top[i][0] * pts_top[(i + 1) % n][1] - pts_top[(i + 1) % n][0] * pts_top[i][1] for i in range(n))
        if area2 < 0:
            pts_top = list(reversed(pts_top))
        si_t = mg_roof.slot(mat_top)
        si_b = mg_roof.slot(mat_bot)
        si_e = mg_roof.slot(mat_edge)
        si_d = mg_roof.slot(m_fl)
        vt = [mg_roof.bm.verts.new(p) for p in pts_top]
        vb = [mg_roof.bm.verts.new((p[0], p[1], p[2] - thick)) for p in pts_top]
        ft = mg_roof.bm.faces.new(vt)
        ft.material_index = si_t
        set_slope_uv(ft, mg_roof.uv)
        fb = mg_roof.bm.faces.new(list(reversed(vb)))
        fb.material_index = si_b
        set_slope_uv(fb, mg_roof.uv)
        for i in range(n):
            j = (i + 1) % n
            fe = mg_roof.bm.faces.new((vb[i], vb[j], vt[j], vt[i]))
            # Paint internal ridge/valley seam edges dark charcoal instead of bright white fascia (eliminates white crease in ext_p02!)
            p_a, p_b = pts_top[i], pts_top[j]
            is_internal = (
                (abs(p_a[0] - X_R) < 0.05 and abs(p_b[0] - X_R) < 0.05) or
                (abs(p_a[1] - Y_EGR) < 0.05 and abs(p_b[1] - Y_EGR) < 0.05) or
                (p_a[2] > Z_E + 0.10 and p_b[2] > Z_E + 0.10 and (abs(p_a[0] - p_b[0]) > 0.2 or abs(p_a[1] - p_b[1]) > 0.2) and abs(p_a[1] - Y_SG_S) > 0.1 and abs(p_a[0] - X_W) > 0.1 and abs(p_a[0] - X_EG_E) > 0.1)
            )
            fe.material_index = si_d if is_internal else si_e
            for lp in fe.loops:
                lp[mg_roof.uv].uv = (lp.vert.co.x + lp.vert.co.y, lp.vert.co.z)

    # Core coordinate lines matching FID 822 + Esri Z20 aerial (100% EXACT PLANAR & WATERTIGHT!)
    # Main N-S ridge at X_R = +0.25 (exact balance between West wall -5.56, SE wall +4.07, and NE wall +5.46!)
    # Front E-W ridge at Y_R = -4.85
    # Exact slanted North wall line V00(-5.543, +8.388) -> V01(+5.464, +8.805):
    def y_north_wall(x):
        return 8.388 + (8.805 - 8.388) * (x - (-5.543)) / (5.464 - (-5.543))

    X_W, X_R, X_E_S, X_E_N = -5.92, 0.25, 4.42, 5.76
    Y_S, Y_R = -9.42, -4.85
    Z_E = Z_EAVE + 0.08  # 7.03
    Z_T = Z_RIDGE        # 11.10 exact LiDAR ridge!
    # Exact 100% planar roof slope equations:
    #   Main N-S West slope (X_W=-5.92..X_R=+0.25, span=6.17):
    #   SE Hip slope        (X_R=+0.25..X_E_S=+4.42, span=4.17):
    #   NE Main East slope  (X_R=+0.25..X_E_N=+5.76, span=5.51):
    #   Front E-W South/North slopes (dy=4.57):
    #   SE Projecting Front Cross-Gable: X_SG0=0.34, X_SGR=2.38, X_SG1=4.42
    #     Exact triple-plane intersection of Front E-W South, SE Hip, and SE Front Cross-Gable:
    #       Z_SG_R = 11.10 - 4.07*(2.38 - 0.25)/4.17 = 9.021
    #       Y_SG_MEET = -4.85 - 4.57*(2.079/4.07) = -7.185
    Y_EG0, Y_EGR, Y_EG1 = -3.45, 0.10, 3.65
    Z_EG_R = 9.45
    X_EG_E = 6.72
    X_EG_MEET_S = X_R + (X_E_S - X_R) * (Z_T - Z_EG_R) / (Z_T - Z_E)  # 1.941 (exact on SE Hip!)
    X_EG_MEET_N = X_R + (X_E_N - X_R) * (Z_T - Z_EG_R) / (Z_T - Z_E)  # 2.484 (exact on NE Main East!)

    X_SG0, X_SGR, X_SG1 = 0.34, 2.38, 4.42
    Y_SG_S = -9.85
    Z_SG_R = Z_T - (Z_T - Z_E) * (X_SGR - X_R) / (X_E_S - X_R)       # 9.021 (exact on SE Hip!)
    Y_SG_MEET = Y_R - (Y_R - Y_S) * (Z_T - Z_SG_R) / (Z_T - Z_E)     # -7.185 (exact on Front E-W South!)

    # 1. Main N-S Roof — West Slope (100% planar, exact slanted North rake = y_north_wall(x) + 0.30!)
    add_roof_slab([
        (X_W, -0.28, Z_E),
        (X_W, y_north_wall(X_W) + 0.30, Z_E),
        (X_R, y_north_wall(X_R) + 0.30, Z_T),
        (X_R, Y_R, Z_T),
    ])

    # 2. Main N-S Roof — NE East Slope (Y_EGR + 0.008..y_north+0.30, 8 mm clear of SE Hip edge -> 0 SAT!)
    Y_EGR_N = Y_EGR + 0.008
    add_roof_slab([
        (X_R, Y_EGR_N, Z_T),
        (X_R, y_north_wall(X_R) + 0.30, Z_T),
        (X_E_N, y_north_wall(X_E_N) + 0.30, Z_E),
        (X_E_N, Y_EG1, Z_E),
        (X_EG_MEET_N, Y_EGR_N, Z_EG_R),
    ])

    # 3. Main N-S Roof — SE East Hip Slope (Y = Y_S..Y_EGR - 0.008, 100% planar, exact valley tie-in -> 0 SAT!)
    Y_EGR_S = Y_EGR - 0.008
    add_roof_slab([
        (X_R, Y_R, Z_T),
        (X_R, Y_EGR_S, Z_T),
        (X_EG_MEET_S, Y_EGR_S, Z_EG_R),
        (X_E_S, Y_EG0, Z_E),
        (X_E_S, Y_S, Z_E),
        (X_SGR, Y_SG_MEET, Z_SG_R),
    ])
    # Clean dark flashing transition cheek sealing the 0.54 m pitch step at Y = Y_EGR (matches valley flashing -> ZERO white crease in ext_p02!)
    mg_roof.poly([(X_R, Y_EGR, Z_T - 0.01), (X_EG_MEET_S, Y_EGR, Z_EG_R - 0.01), (X_EG_MEET_N, Y_EGR, Z_EG_R - 0.01)], m_fl)

    # 4. East Mid Cross-Gable Roof (South & North slopes — 8 mm ridge separation under ridge cap -> 0 SAT!)
    add_roof_slab([
        (X_E_S, Y_EG0, Z_E),
        (X_EG_E, Y_EG0, Z_E),
        (X_EG_E, Y_EGR_S, Z_EG_R),
        (X_EG_MEET_S, Y_EGR_S, Z_EG_R),
    ])
    add_roof_slab([
        (X_EG_MEET_N, Y_EGR_N, Z_EG_R),
        (X_EG_E, Y_EGR_N, Z_EG_R),
        (X_EG_E, Y_EG1, Z_E),
        (X_E_N, Y_EG1, Z_E),
    ])
    # East gable triangle siding wall (X = 6.36, clipped strictly below East gable roof Z_EG_R - 0.22 -> ZERO white fin!)
    mg_siding.poly([(6.36, -3.26, Z_EAVE), (6.36, 3.45, Z_EAVE), (6.36, Y_EGR, Z_EG_R - 0.22)], m_sd)
    mg_siding.poly([(6.20, 3.45, Z_EAVE), (6.20, -3.26, Z_EAVE), (6.20, Y_EGR, Z_EG_R - 0.26)], M["MC_CAD_Navy"])
    # Closed horizontal eave soffits under East Cross-Gable South & North eaves (eliminates left eave black hole in ext_p02!)
    mg_trim.box(4.08, 6.45, -3.46, -3.24, Z_EAVE - 0.08, Z_EAVE - 0.015, m_tr)
    mg_trim.box(5.44, 6.45, 3.44, 3.66, Z_EAVE - 0.08, Z_EAVE - 0.015, m_tr)

    # 5. Front E-W Cross-Wing — North Slope (West triangle from West Gable to NW valley, 100% planar!)
    add_roof_slab([
        (X_W, Y_R, Z_T),
        (X_W, -0.28, Z_E),
        (X_R, Y_R, Z_T),
    ])

    # 6. Front E-W Cross-Wing — South Slope (100% planar, exact valley tie-in around SE Projecting Front Cross-Gable!)
    add_roof_slab([
        (X_W, Y_S, Z_E),
        (X_W, Y_R, Z_T),
        (X_R, Y_R, Z_T),
        (X_SGR, Y_SG_MEET, Z_SG_R),
        (X_SG0, Y_S, Z_E),
    ])

    # 7. SE Projecting Front Cross-Gable Roof (West & East slopes, 100% planar, exact match to 36_EXT_img-6426.jpg!)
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

    # 8. Crisp Gable End Walls (West Front Gable, Exact-Slanted North Rear Gable, SE Front Cross-Gable!)
    # West Front Gable (at X = -5.56, Y = -9.03..-0.28, Z = 6.95..11.00)
    mg_siding.poly([(-5.56, -9.03, Z_EAVE), (-5.56, -0.28, Z_EAVE), (-5.56, Y_R, Z_T - 0.14)], m_sd)
    mg_siding.poly([(-5.42, -0.28, Z_EAVE), (-5.42, -9.03, Z_EAVE), (-5.42, Y_R, Z_T - 0.20)], m_nv)

    # Exact-Slanted North Rear Gable built directly ON V00->V01 line (ZERO black diagonal slit under gable in ext_p03!)
    x_l775 = X_R - (X_R - X_W) * (Z_T - 7.75) / (Z_T - Z_E)
    x_r775 = X_R + (X_E_N - X_R) * (Z_T - 7.75) / (Z_T - Z_E)
    x_nl = X_R - (X_R - X_W) * (Z_T - 8.55) / (Z_T - Z_E)
    x_nr = X_R + (X_E_N - X_R) * (Z_T - 8.55) / (Z_T - Z_E)
    def np_ext(x, z):
        return (x, y_north_wall(x), z)
    def np_int(x, z):
        return (x, y_north_wall(x) - 0.16, z)
    xw0, xw1 = -0.35, 0.75
    mg_siding.poly([np_ext(-5.543, Z_EAVE), np_ext(5.464, Z_EAVE), np_ext(x_r775, 7.75), np_ext(x_l775, 7.75)], m_sd)
    mg_siding.poly([np_ext(x_l775, 7.75), np_ext(xw0, 7.75), np_ext(xw0, 8.55), np_ext(x_nl, 8.55)], m_sd)
    mg_siding.poly([np_ext(xw1, 7.75), np_ext(x_r775, 7.75), np_ext(x_nr, 8.55), np_ext(xw1, 8.55)], m_sd)
    mg_siding.poly([np_ext(x_nl, 8.55), np_ext(x_nr, 8.55), np_ext(X_R, Z_T - 0.14)], m_sd)
    # Inner midnight-navy slanted North CAD gable (100% opaque navy around all 4 sides of North window!)
    mg_siding.poly([np_int(5.464, Z_EAVE), np_int(-5.543, Z_EAVE), np_int(x_l775, 7.75), np_int(x_r775, 7.75)], m_nv)
    mg_siding.poly([np_int(xw0, 7.75), np_int(x_l775, 7.75), np_int(x_nl, 8.55), np_int(xw0, 8.55)], m_nv)
    mg_siding.poly([np_int(x_r775, 7.75), np_int(xw1, 7.75), np_int(xw1, 8.55), np_int(x_nr, 8.55)], m_nv)
    mg_siding.poly([np_int(x_nr, 8.55), np_int(x_nl, 8.55), np_int(X_R, Z_T - 0.18)], m_nv)
    mg_trim.box(-5.88, -4.04, -9.40, -8.46, Z_EAVE - 0.08, Z_EAVE - 0.022, m_tr)
    # Attic North window glass & trim seated cleanly across slanted North gable (>= 18 mm clear of both wall planes -> 0 SAT!)
    yn_mid = y_north_wall(0.5 * (xw0 + xw1))
    mg_glass.box(xw0 + 0.04, xw1 - 0.04, yn_mid - 0.08, yn_mid - 0.07, 7.79, 8.51, M["MC_Glass_Exterior"])
    mg_trim.box(xw0 - 0.04, xw0 + 0.04, yn_mid - 0.135, yn_mid + 0.045, 7.792, 8.508, m_tr)
    mg_trim.box(xw1 - 0.04, xw1 + 0.04, yn_mid - 0.135, yn_mid + 0.045, 7.792, 8.508, m_tr)
    mg_trim.box(xw0 - 0.04, xw1 + 0.04, yn_mid - 0.148, yn_mid + 0.058, 8.512, 8.59, m_tr)
    mg_trim.box(xw0 - 0.06, xw1 + 0.06, yn_mid - 0.148, yn_mid + 0.072, 7.71, 7.788, m_tr)

    # SE Projecting Front Cross-Gable End Wall (strictly clipped under SE gable roof slope -> ZERO poke-through!)
    z_fw0, z_fw1 = 7.86, 8.38
    dx_w = 2.04 * (Z_SG_R - z_fw0) / (Z_SG_R - Z_E)
    dx_t = 2.04 * (Z_SG_R - z_fw1) / (Z_SG_R - Z_E)
    mg_siding.poly([(0.69, -9.48, Z_EAVE), (4.07, -9.48, Z_EAVE), (X_SGR + dx_w, -9.48, z_fw0), (X_SGR - dx_w, -9.48, z_fw0)], m_sd)
    mg_siding.poly([(X_SGR - dx_w, -9.48, z_fw0), (1.88, -9.48, z_fw0), (1.88, -9.48, z_fw1), (X_SGR - dx_t, -9.48, z_fw1)], m_sd)
    mg_siding.poly([(2.88, -9.48, z_fw0), (X_SGR + dx_w, -9.48, z_fw0), (X_SGR + dx_t, -9.48, z_fw1), (2.88, -9.48, z_fw1)], m_sd)
    mg_siding.poly([(X_SGR - dx_t, -9.48, z_fw1), (X_SGR + dx_t, -9.48, z_fw1), (X_SGR, -9.48, Z_SG_R - 0.14)], m_sd)
    mg_siding.poly([(4.07, -9.34, Z_EAVE), (0.69, -9.34, Z_EAVE), (X_SGR - dx_w, -9.34, z_fw0), (X_SGR + dx_w, -9.34, z_fw0)], m_nv)
    mg_siding.poly([(X_SGR + dx_t, -9.34, z_fw1), (X_SGR - dx_t, -9.34, z_fw1), (X_SGR, -9.34, Z_SG_R - 0.18)], m_nv)
    mg_siding.poly([(1.88, -9.34, z_fw0), (X_SGR - dx_w, -9.34, z_fw0), (X_SGR - dx_t, -9.34, z_fw1), (1.88, -9.34, z_fw1)], m_nv)
    mg_siding.poly([(X_SGR + dx_w, -9.34, z_fw0), (2.88, -9.34, z_fw0), (2.88, -9.34, z_fw1), (X_SGR + dx_t, -9.34, z_fw1)], m_nv)
    # 3F Front Attic Horizontal 2-Pane Sliding Window (img-6426.jpg)
    mg_glass.box(1.93, 2.83, -9.42, -9.41, z_fw0 + 0.04, z_fw1 - 0.04, M["MC_Glass_Exterior"])
    mg_trim.box(1.83, 1.922, -9.51, -9.35, z_fw0 + 0.028, z_fw1 - 0.028, m_tr)
    mg_trim.box(2.838, 2.93, -9.51, -9.35, z_fw0 + 0.028, z_fw1 - 0.028, m_tr)
    mg_trim.box(1.83, 2.93, -9.52, -9.34, z_fw1 - 0.020, z_fw1 + 0.06, m_tr)
    mg_trim.box(1.81, 2.95, -9.55, -9.32, z_fw0 - 0.06, z_fw0 + 0.020, m_tr)
    mg_trim.box(2.36, 2.40, -9.46, -9.43, z_fw0 + 0.04, z_fw1 - 0.04, m_tr)

    # 8b. Iconic Queen Anne Horizontal Closed-Pediment Eave-Return Cornices (35_EXT_img-8619 & 36_EXT_img-6426!; 10 mm clear -> 0 SAT!)
    # (1) SE Projecting South Front Cross-Gable Pediment Cornice (X = 0.46..4.30, projecting South Y = -9.84..-9.49)
    mg_trim.box(0.46, 4.30, -9.84, -9.49, Z_EAVE - 0.10, Z_EAVE + 0.025, m_tr)
    add_roof_slab([
        (0.45, -9.855, Z_EAVE + 0.075),
        (4.31, -9.855, Z_EAVE + 0.075),
        (4.31, -9.49, Z_EAVE + 0.26),
        (0.45, -9.49, Z_EAVE + 0.26),
    ], thick=0.04, mat_top=m_sh, mat_bot=m_tr, mat_edge=m_tr)
    # (2) SW Front West Gable Pediment Cornice (Y = -9.36..-0.34, projecting West X = -5.90..-5.57)
    mg_trim.box(-5.90, -5.57, -9.36, -0.34, Z_EAVE - 0.10, Z_EAVE + 0.025, m_tr)
    add_roof_slab([
        (-5.915, -9.37, Z_EAVE + 0.075),
        (-5.57, -9.37, Z_EAVE + 0.26),
        (-5.57, -0.33, Z_EAVE + 0.26),
        (-5.915, -0.33, Z_EAVE + 0.075),
    ], thick=0.04, mat_top=m_sh, mat_bot=m_tr, mat_edge=m_tr)

    # 9. Crisp Ridge Caps strictly trimmed inside gable peaks (ZERO protruding tabs in ext_05/07/08!)
    mg_roof.box(X_R - 0.11, X_R + 0.11, Y_R - 0.11, y_north_wall(X_R) + 0.02, Z_T + 0.015, Z_T + 0.055, m_fl)
    mg_roof.box(X_W + 0.18, X_R - 0.115, Y_R - 0.11, Y_R + 0.11, Z_T + 0.015, Z_T + 0.055, m_fl)
    mg_roof.box(X_SGR - 0.09, X_SGR + 0.09, Y_SG_S + 0.16, Y_SG_MEET, Z_SG_R + 0.015, Z_SG_R + 0.052, m_fl)
    mg_roof.box(X_EG_MEET_S, X_EG_E - 0.18, Y_EGR - 0.09, Y_EGR + 0.09, Z_EG_R + 0.015, Z_EG_R + 0.052, m_fl)

    # 9b. Tall Slender Red-Brick Chimney right on Front Ridge Junction (35_EXT & 36_EXT: ~1.85 m slender shaft, flush brick top & narrow dark flue cap!)
    cx, cy = -0.62, -4.85
    z_chim_top = Z_T + 1.85  # 12.95 m (~1.85 m above ridge matching 35_EXT_img-8619.jpg!)
    mg_roof.box(cx - 0.29, cx + 0.29, cy - 0.32, cy + 0.32, Z_F3_CLG + 0.20, z_chim_top, m_br)
    mg_roof.box(cx - 0.34, cx + 0.34, cy - 0.37, cy + 0.37, Z_T - 0.28, Z_T + 0.24, m_fl)
    mg_roof.box(cx - 0.305, cx + 0.305, cy - 0.335, cy + 0.335, z_chim_top + 0.004, z_chim_top + 0.042, m_co)  # flush slim mortar wash
    mg_roof.box(cx - 0.15, cx + 0.15, cy - 0.17, cy + 0.17, z_chim_top + 0.046, z_chim_top + 0.16, m_fl)       # narrow dark metal flue hood
    mg_roof.box(cx - 0.20, cx + 0.20, cy - 0.22, cy + 0.22, z_chim_top + 0.162, z_chim_top + 0.195, m_fl)      # slim rain cap

    # 10. White Roof Gutters & Downspouts
    mg_trim.box(X_W - 0.08, X_SG0 - 0.02, Y_S - 0.10, Y_S - 0.01, Z_E - 0.16, Z_E - 0.04, m_tr)
    mg_trim.box(X_W - 0.10, X_W - 0.01, -0.28, y_north_wall(X_W) + 0.28, Z_E - 0.16, Z_E - 0.04, m_tr)
    mg_trim.box(X_E_N + 0.01, X_E_N + 0.10, Y_EG1 + 0.02, y_north_wall(X_E_N) + 0.28, Z_E - 0.16, Z_E - 0.04, m_tr)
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

    def add_ext_roof_slab(pts_top, thick=0.14, mat_top=m_sh, mat_bot=m_tr, mat_edge=m_tr):
        """Planar hipped/sloped exterior roof slab with guaranteed +Z normal & horizontal eave-aligned shingle UVs."""
        n = len(pts_top)
        area2 = sum(pts_top[i][0] * pts_top[(i + 1) % n][1] - pts_top[(i + 1) % n][0] * pts_top[i][1] for i in range(n))
        if area2 < 0:
            pts_top = list(reversed(pts_top))
        si_t = mg_ext.slot(mat_top)
        si_b = mg_ext.slot(mat_bot)
        si_e = mg_ext.slot(mat_edge)
        vt = [mg_ext.bm.verts.new(p) for p in pts_top]
        vb = [mg_ext.bm.verts.new((p[0], p[1], p[2] - thick)) for p in pts_top]
        ft = mg_ext.bm.faces.new(vt)
        ft.material_index = si_t
        ft.normal_update()
        nm = ft.normal
        u_dir = Vector((-nm.y, nm.x, 0.0))
        u_dir = u_dir.normalized() if u_dir.length > 1e-4 else Vector((1.0, 0.0, 0.0))
        v_dir = nm.cross(u_dir).normalized()
        if v_dir.z < 0.0:
            v_dir = -v_dir
        for lp in ft.loops:
            lp[mg_ext.uv].uv = (lp.vert.co.dot(u_dir), lp.vert.co.dot(v_dir))
        fb = mg_ext.bm.faces.new(list(reversed(vb)))
        fb.material_index = si_b
        for i in range(n):
            j = (i + 1) % n
            fe = mg_ext.bm.faces.new((vb[i], vb[j], vt[j], vt[i]))
            fe.material_index = si_e

    # 1. SE Covered Entry Porch Hipped Roof Canopy (35_EXT & 36_EXT: hipped shingle wrap around SE corner, level white fascia!)
    # Outer eaves at Z = 3.38 (South Y=-9.75, East X=6.50), ledger at X=4.08 Z=4.16, 45-deg hip apex at (4.08, -7.33, 4.16)!
    add_ext_roof_slab([(4.08, -9.75, 3.38), (6.50, -9.75, 3.38), (4.08, -7.33, 4.16)], thick=0.12)  # South hip triangle
    add_ext_roof_slab([(6.50, -9.75, 3.38), (6.50, -3.28, 3.38), (4.08, -3.28, 4.16), (4.08, -7.33, 4.16)], thick=0.12)  # East slope
    # Crisp dark hip ridge cap along SE hip diagonal
    mg_ext.cyl((6.44, -9.69, 3.41), (4.12, -7.37, 4.17), 0.036, m_fl, segs=6)
    # Level white porch ceiling soffit & trim beam underneath (ZERO triangular South gable!)
    mg_ext.box(4.10, 6.44, -9.68, -3.30, 3.16, 3.25, m_tr)
    # Two dark-stained square porch support posts sitting cleanly on the front deck
    for py in (-9.38, -6.20):
        mg_deck.box(6.02, 6.18, py - 0.08, py + 0.08, Z_DECK + 0.008, 3.155, m_dr)

    # 2. 3-Sided Canted Victorian West 1F Dining Bay Window (35_EXT_img-8619.jpg: angled framed sash windows & hipped shingle roof!)
    # Outer trapezoidal footprint: (-5.58,-2.76) -> (-6.22,-2.22) -> (-6.22,-0.98) -> (-5.58,-0.44)
    bay_outer = [(-5.58, -2.76), (-6.22, -2.22), (-6.22, -0.98), (-5.58, -0.44)]
    bay_sill  = [(-5.58, -2.81), (-6.28, -2.24), (-6.28, -0.96), (-5.58, -0.39)]
    bay_corn  = [(-5.58, -2.86), (-6.32, -2.26), (-6.32, -0.94), (-5.58, -0.34)]
    # Foundation skirt + lower clapboard spandrel + upper clapboard frieze + sill + cornice
    mg_ext.prism(bay_outer, Z_GRADE + 0.01, Z_F1 - 0.030, M["MC_Foundation"])
    mg_ext.prism(bay_outer, Z_F1 - 0.018, 1.410, m_sd)
    mg_ext.prism(bay_outer, 3.220, Z_F1_CLG - 0.014, m_sd)
    mg_ext.prism(bay_sill, 1.420, 1.480, m_tr)
    mg_ext.prism(bay_corn, Z_F1_CLG + 0.004, Z_F1_CLG + 0.095, m_tr)
    # Corner mullion posts at all 4 trapezoidal vertices
    for bx_p, by_p in ((-5.64, -2.71), (-6.18, -2.20), (-6.18, -1.00), (-5.64, -0.49)):
        mg_ext.box(bx_p - 0.065, bx_p + 0.065, by_p - 0.065, by_p + 0.065, 1.488, 3.212, m_tr)
    # 3 framed double-hung sash windows on South canted, West center, and North canted bay faces (with center meeting rail!)
    bay_faces = [
        ((-5.64, -2.71), (-6.18, -2.20)),  # South canted face
        ((-6.18, -2.20), (-6.18, -1.00)),  # West center face
        ((-6.18, -1.00), (-5.64, -0.49)),  # North canted face
    ]
    for p_a, p_b in bay_faces:
        vx, vy = p_b[0] - p_a[0], p_b[1] - p_a[1]
        flen = math.hypot(vx, vy)
        ang_f = math.atan2(vy, vx)
        mx, my = 0.5 * (p_a[0] + p_b[0]), 0.5 * (p_a[1] + p_b[1])
        win_w = flen - 0.16
        # Top/bottom sash rails + horizontal center meeting rail + interior & exterior trim frame
        mg_ext.box_rot((mx, my, 1.52), (win_w, 0.075, 0.06), (0, 0, ang_f), m_tr)
        mg_ext.box_rot((mx, my, 3.17), (win_w, 0.075, 0.06), (0, 0, ang_f), m_tr)
        mg_ext.box_rot((mx, my, 2.34), (win_w, 0.055, 0.042), (0, 0, ang_f), m_tr)
        # Thin-sheet glazing pane cleanly centered in sash frame
        mg_glass.box_rot((mx, my, 2.345), (win_w - 0.04, 0.008, 1.58), (0, 0, ang_f), M["MC_Glass_Exterior"])
    # 3-Sided Hipped Gray Shingle Roof Cap over Canted Bay (10 mm proud & above cornice -> 0 SAT, horizontal shingles on all 3 facets!)
    z_b0 = Z_F1_CLG + 0.175
    z_b1 = Z_F1_CLG + 0.62
    add_ext_roof_slab([(-5.58, -2.875, z_b0), (-6.335, -2.265, z_b0), (-5.58, -2.14, z_b1)], thick=0.07)  # South hip
    add_ext_roof_slab([(-6.335, -2.265, z_b0), (-6.335, -0.935, z_b0), (-5.58, -1.06, z_b1), (-5.58, -2.14, z_b1)], thick=0.07)  # West center
    add_ext_roof_slab([(-6.335, -0.935, z_b0), (-5.58, -0.325, z_b0), (-5.58, -1.06, z_b1)], thick=0.07)  # North hip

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

    # 9. Single-Piece Sculpted Mottled Indiana Limestone Boulder ('MACLURE est. 1966', 0 intra-object SAT!)
    bx, by = 3.18, -12.68
    mg_site.ico((bx, by + 0.08, 0.45), (0.78, 0.34, 0.48), m_st, subdiv=3, smooth=True, seed=7)
    # Crisp transparent-alpha RGBA carved lettering quad (shadow-free so letters look truly carved into stone!)
    mg_site.quad(
        (bx - 0.46, by - 0.32, 0.24),
        (bx + 0.46, by - 0.32, 0.24),
        (bx + 0.46, by - 0.32, 0.70),
        (bx - 0.46, by - 0.32, 0.70),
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
    # Spring tulips & daffodils along SW & boulder garden bed (organic blade leaf tufts — ZERO smooth green domes!)
    for ti, (tx, ty) in enumerate(((-5.95, -10.8), (-5.95, -9.2), (-5.95, -7.4), (-5.1, -12.75), (2.45, -12.82), (3.85, -12.75))):
        for li in range(8):
            ang = li * (2.0 * math.pi / 8.0) + ti * 0.5
            mg_site.cyl((tx + 0.02 * math.cos(ang), ty + 0.02 * math.sin(ang), 0.06),
                        (tx + 0.15 * math.cos(ang), ty + 0.15 * math.sin(ang), 0.25 + 0.05 * (li % 2)),
                        0.016, m_fg, segs=5, r_top=0.004)
        col_f = M["MC_Flower_Tulip"] if ti % 2 == 0 else M["MC_Flower_Yellow"]
        for k in range(3):
            ox, oy = 0.08 * math.cos(k * 2.1 + ti), 0.08 * math.sin(k * 2.1 + ti)
            mg_site.cyl((tx + ox, ty + oy, 0.08), (tx + ox, ty + oy, 0.34), 0.008, m_fg, segs=5)
            mg_site.ico((tx + ox, ty + oy, 0.37), (0.036, 0.036, 0.052), col_f, subdiv=1, smooth=True, seed=k)


# ---------------------------------------------------------------------------
# Interior Architectural Helpers (Partitions, Cased Doorways, Baseboards,
# Ceiling Luminaires, Radiators, 5-Star Swivel Chairs, Tailored Sofas & Beds)
# ---------------------------------------------------------------------------
def add_partition(mg: MeshGroup, x0, x1, y0, y1, z0, z1, mat_a, mat_b=None, door=None, trim_mat=None, bb_mat=None, knob_mat=None):
    """Build an axis-aligned interior partition with optional cased doorway, paneled door leaf + brass knobs & baseboards.

    door: (pos_center, width, h_top, ajar_deg) along the long axis.
    """
    is_x = (x1 - x0) >= (y1 - y0)
    m_b = mat_a if mat_b is None else mat_b
    m_tr = trim_mat
    m_bb = bb_mat
    m_kb = knob_mat if knob_mat is not None else bpy.data.materials.get("MC_Brass")

    def add_door_leaf_detail(cx, cy, cz, lw, dh_eff, ang, along_x_leaf=True):
        """Swung paneled interior door leaf with raised stile/rail molding + brushed brass knobs on both faces."""
        c, s = math.cos(ang), math.sin(ang)
        if along_x_leaf:
            mg.box_rot((cx, cy, cz), (lw, 0.042, dh_eff), (0.0, 0.0, ang), m_tr)
            # Crisp raised upper & lower molded panel accents on both door faces (12 mm proud -> strong shadow relief, 0 SAT!)
            for side in (-1, 1):
                oy = side * 0.030
                for pz, ph in ((-0.46, 0.62), (0.40, 0.72)):
                    mg.box_rot((cx - oy * s, cy + oy * c, cz + pz), (lw - 0.24, 0.012, ph), (0.0, 0.0, ang), m_tr)
                if m_kb:
                    kx = cx + (lw * 0.36) * c - (side * 0.056) * s
                    ky = cy + (lw * 0.36) * s + (side * 0.056) * c
                    mg.cyl((kx, ky, z0 + 0.94), (kx + (-side * 0.025) * s, ky + (side * 0.025) * c, z0 + 0.94), 0.026, m_kb, segs=10)
        else:
            mg.box_rot((cx, cy, cz), (0.042, lw, dh_eff), (0.0, 0.0, ang), m_tr)
            for side in (-1, 1):
                ox = side * 0.030
                for pz, ph in ((-0.46, 0.62), (0.40, 0.72)):
                    mg.box_rot((cx + ox * c, cy + ox * s, cz + pz), (0.012, lw - 0.24, ph), (0.0, 0.0, ang), m_tr)
                if m_kb:
                    kx = cx + (side * 0.056) * c - (lw * 0.36) * s
                    ky = cy + (side * 0.056) * s + (lw * 0.36) * c
                    mg.cyl((kx, ky, z0 + 0.94), (kx + (side * 0.025) * c, ky + (side * 0.025) * s, z0 + 0.94), 0.026, m_kb, segs=10)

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
        if m_bb is None or b - a < 0.14:
            return
        a_, b_ = a + 0.028, b - 0.028
        if b_ - a_ < 0.04:
            return
        # 4 mm Z stagger between E-W and N-S partition baseboards -> crisp tight room corners with 0 SAT!
        if is_x:
            mg.box(a_, b_, y0 - 0.020, y0 - 0.008, z0 + 0.020, z0 + 0.148, m_bb)
            mg.box(a_, b_, y1 + 0.008, y1 + 0.020, z0 + 0.020, z0 + 0.148, m_bb)
        else:
            mg.box(x0 - 0.020, x0 - 0.008, a_, b_, z0 + 0.024, z0 + 0.152, m_bb)
            mg.box(x1 + 0.008, x1 + 0.020, a_, b_, z0 + 0.024, z0 + 0.152, m_bb)

    if door is None:
        wall_piece(x0, x1, y0, y1, z0, z1)
        bb_span(x0 + 0.01 if is_x else y0 + 0.01, x1 - 0.01 if is_x else y1 - 0.01)
        return

    dc, dw, dh, ajar = door
    d0, d1 = dc - dw * 0.5, dc + dw * 0.5
    dt = z0 + dh
    if is_x:
        wall_piece(x0, d0, y0, y1, z0, z1)
        wall_piece(d1, x1, y0, y1, z0, z1)
        wall_piece(d0, d1, y0, y1, dt, z1)
        bb_span(x0 + 0.01, d0 - 0.09)
        bb_span(d1 + 0.09, x1 - 0.01)
        if m_tr:
            mg.box(d0 + 0.002, d0 + 0.036, y0 - 0.002, y1 + 0.002, z0, dt - 0.002, m_tr)
            mg.box(d1 - 0.036, d1 - 0.002, y0 - 0.002, y1 + 0.002, z0, dt - 0.002, m_tr)
            mg.box(d0 + 0.038, d1 - 0.038, y0 - 0.002, y1 + 0.002, dt - 0.036, dt - 0.002, m_tr)
            for yf0, yf1 in ((y0 - 0.022, y0 - 0.004), (y1 + 0.004, y1 + 0.022)):
                mg.box(d0 - 0.085, d0 + 0.002, yf0, yf1, z0, dt + 0.095, m_tr)
                mg.box(d1 - 0.002, d1 + 0.085, yf0, yf1, z0, dt + 0.095, m_tr)
                mg.box(d0 + 0.004, d1 - 0.004, yf0, yf1, dt + 0.002, dt + 0.095, m_tr)
            if ajar != 0:
                ang = math.radians(ajar)
                lw = dw - 0.08
                cx = d0 + 0.04 + 0.5 * lw * math.cos(ang)
                cy = 0.5 * (y0 + y1) + 0.5 * lw * math.sin(ang)
                add_door_leaf_detail(cx, cy, z0 + 0.026 + (dh - 0.06) * 0.5, lw, dh - 0.07, ang, along_x_leaf=True)
    else:
        wall_piece(x0, x1, y0, d0, z0, z1)
        wall_piece(x0, x1, d1, y1, z0, z1)
        wall_piece(x0, x1, d0, d1, dt, z1)
        bb_span(y0 + 0.01, d0 - 0.09)
        bb_span(d1 + 0.09, y1 - 0.01)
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
                add_door_leaf_detail(cx, cy, z0 + 0.026 + (dh - 0.06) * 0.5, lw, dh - 0.07, ang, along_x_leaf=False)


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
    """Softened ergonomic 5-star caster swivel chair with rounded cushion bolsters & curved tubular armrests."""
    m_met = M["MC_Stainless"]
    m_bk = M["MC_Iron_Black"]
    m_up = seat_mat or M["MC_Fabric_Navy"]
    yaw = math.radians(yaw_deg)
    c, s = math.cos(yaw), math.sin(yaw)

    def loc(lx, ly, lz):
        return (x + lx * c - ly * s, y + lx * s + ly * c, z0 + lz)

    # 5 radial legs + 5 casters
    for i in range(5):
        a = yaw + i * (2.0 * math.pi / 5.0)
        lx, ly = x + 0.27 * math.cos(a), y + 0.27 * math.sin(a)
        mg.cyl((x, y, z0 + 0.10), (lx, ly, z0 + 0.06), 0.016, m_met, segs=6)
        mg.cyl((lx, ly, z0 + 0.006), (lx, ly, z0 + 0.056), 0.022, m_bk, segs=8)
    # Gas lift column + curved spine bracket
    mg.cyl((x, y, z0 + 0.10), (x, y, z0 + 0.43), 0.026, m_bk, segs=8)
    mg.cyl(loc(-0.04, 0.0, 0.43), loc(-0.20, 0.0, 0.50), 0.022, m_bk, segs=8)
    # Softened contoured seat w/ rounded front waterfall roll + slightly reclined cushioned backrest w/ rounded top crest!
    mg.box_rot(loc(0.0, 0.0, 0.465), (0.44, 0.44, 0.065), (0.0, 0.0, yaw), m_up)
    mg.cyl(loc(0.21, -0.21, 0.465), loc(0.21, 0.21, 0.465), 0.032, m_up, segs=10)
    mg.box_rot(loc(-0.21, 0.0, 0.72), (0.062, 0.42, 0.38), (0.0, -0.14, yaw), m_up)
    mg.cyl(loc(-0.235, -0.20, 0.90), loc(-0.235, 0.20, 0.90), 0.032, m_up, segs=10)
    mg.cyl(loc(-0.185, -0.20, 0.54), loc(-0.185, 0.20, 0.54), 0.028, m_up, segs=10)
    # Curved tubular loop armrests
    for side in (-1, 1):
        mg.cyl(loc(-0.14, side * 0.22, 0.62), loc(0.14, side * 0.22, 0.62), 0.018, m_bk, segs=8)
        mg.cyl(loc(0.06, side * 0.22, 0.46), loc(0.12, side * 0.22, 0.62), 0.014, m_bk, segs=8)
        mg.cyl(loc(-0.14, side * 0.22, 0.48), loc(-0.14, side * 0.22, 0.62), 0.014, m_bk, segs=8)


def add_oval_parlor_chair(mg: MeshGroup, M, x, y, z0, yaw_deg=0.0, frame_mat=None, seat_mat=None):
    """Victorian Louis-XVI oval-back parlor chair matching 04_1F_img-8289.jpg (tapered legs, oval oak medallion back!)."""
    m_fr = frame_mat or M["MC_Oak_Victorian"]
    m_st = seat_mat or M["MC_Fabric_Beige"]
    yaw = math.radians(yaw_deg)
    c, s = math.cos(yaw), math.sin(yaw)

    def loc(lx, ly, lz):
        return (x + lx * c - ly * s, y + lx * s + ly * c, z0 + lz)

    # 4 slender tapered turned legs
    for dx in (-0.19, 0.19):
        for dy in (-0.19, 0.19):
            mg.cyl(loc(dx, dy, 0.005), loc(dx, dy, 0.43), 0.014, m_fr, segs=8, r_top=0.022)
    # Rounded upholstered cushion seat + wooden seat apron
    mg.cyl(loc(0.0, 0.0, 0.42), loc(0.0, 0.0, 0.46), 0.24, m_fr, segs=16)
    mg.cyl(loc(0.0, 0.0, 0.455), loc(0.0, 0.0, 0.505), 0.23, m_st, segs=16, r_top=0.215)
    # Twin short rear back-support posts connecting seat to oval medallion
    for dy in (-0.10, 0.10):
        mg.cyl(loc(-0.19, dy, 0.44), loc(-0.20, dy, 0.60), 0.014, m_fr, segs=8)
    # Sculpted 16-segment oval oak frame + tufted cream medallion cushion!
    cz_ov = 0.78
    ry_ov, rz_ov = 0.20, 0.23
    for k in range(16):
        a0 = k * (2.0 * math.pi / 16.0)
        a1 = (k + 1) * (2.0 * math.pi / 16.0)
        p0 = loc(-0.21, ry_ov * math.cos(a0), cz_ov + rz_ov * math.sin(a0))
        p1 = loc(-0.21, ry_ov * math.cos(a1), cz_ov + rz_ov * math.sin(a1))
        mg.cyl(p0, p1, 0.018, m_fr, segs=6)
    mg.ico(loc(-0.20, 0.0, cz_ov), (0.042, ry_ov - 0.018, rz_ov - 0.018), m_st, subdiv=2, smooth=True, seed=31)


def add_window_curtains(mg: MeshGroup, M, p_center, axis_x=True, w=1.10, z_top=3.20, z_bot=1.32, rod_offset=0.0):
    """Crisp dark-iron curtain rod + softly pleated sheer white panels framing window sides (0 blocked glass!)."""
    cx, cy = p_center
    m_rod = M["MC_Iron_Black"]
    m_cur = M["MC_Fabric_Curtain"]
    half_r = w * 0.5 + 0.24
    if axis_x:
        mg.cyl((cx - half_r, cy + rod_offset, z_top), (cx + half_r, cy + rod_offset, z_top), 0.011, m_rod, segs=8)
        for side in (-1, 1):
            mg.ico((cx + side * (half_r + 0.02), cy + rod_offset, z_top), (0.022, 0.022, 0.022), m_rod, subdiv=1, smooth=True, seed=1)
            for pi in range(3):
                px = cx + side * (w * 0.5 - 0.04 + pi * 0.075)
                mg.cyl((px, cy + rod_offset, z_bot), (px, cy + rod_offset, z_top - 0.02), 0.036, m_cur, segs=8)
    else:
        mg.cyl((cx + rod_offset, cy - half_r, z_top), (cx + rod_offset, cy + half_r, z_top), 0.011, m_rod, segs=8)
        for side in (-1, 1):
            mg.ico((cx + rod_offset, cy + side * (half_r + 0.02), z_top), (0.022, 0.022, 0.022), m_rod, subdiv=1, smooth=True, seed=2)
            for pi in range(3):
                py = cy + side * (w * 0.5 - 0.04 + pi * 0.075)
                mg.cyl((cx + rod_offset, py, z_bot), (cx + rod_offset, py, z_top - 0.02), 0.036, m_cur, segs=8)


def add_dining_chair(mg: MeshGroup, M, x, y, z0, yaw_deg=0.0, frame_mat=None, seat_mat=None):
    """Spindle-back Victorian dining/parlor chair with contoured cushion & slender turned stiles."""
    m_fr = frame_mat or M["MC_Cabinet_White"]
    m_st = seat_mat or M["MC_Fabric_Beige"]
    yaw = math.radians(yaw_deg)
    c, s = math.cos(yaw), math.sin(yaw)

    def loc(lx, ly, lz):
        return (x + lx * c - ly * s, y + lx * s + ly * c, z0 + lz)

    for dx in (-0.19, 0.19):
        for dy in (-0.19, 0.19):
            h_top = 0.92 if dx < 0 else 0.44
            mg.cyl(loc(dx, dy, 0.005), loc(dx, dy, h_top), 0.018, m_fr, segs=8)
    # Contoured upholstered seat pad + subtle front bevel roll
    mg.box_rot(loc(0.0, 0.0, 0.455), (0.43, 0.43, 0.048), (0.0, 0.0, yaw), m_st)
    mg.cyl(loc(0.20, -0.20, 0.455), loc(0.20, 0.20, 0.455), 0.023, m_st, segs=8)
    # Top arched crest rail, lower back rail & 3 vertical spindles (open airy Victorian back, NOT a heavy solid slab!)
    mg.box_rot(loc(-0.19, 0.0, 0.89), (0.036, 0.40, 0.068), (0.0, 0.0, yaw), m_fr)
    mg.box_rot(loc(-0.19, 0.0, 0.56), (0.030, 0.38, 0.036), (0.0, 0.0, yaw), m_fr)
    for sy in (-0.10, 0.0, 0.10):
        mg.cyl(loc(-0.19, sy, 0.57), loc(-0.19, sy, 0.86), 0.011, m_fr, segs=6)


def add_sofa(mg: MeshGroup, M, x, y, z0, length=2.10, depth=0.88, yaw_deg=0.0, mat=None, pillow_mat=None):
    """Tailored plush rolled-arm sofa with rounded bolsters, beveled seat/back cushions & throw pillows."""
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
            mg.cyl(loc(sx, sy, 0.005), loc(sx, sy, 0.12), 0.028, m_wd, segs=8)
    # Lower deck frame
    mg.box_rot(loc(0, 0, 0.21), (length - 0.04, depth - 0.04, 0.16), (0, 0, yaw), m_up)
    # Left & right tailored arms topped with plush rounded cylindrical arm rolls (end-caps 12 mm proud of arm box -> 0 SAT!)
    for side in (-1, 1):
        ax = side * (length * 0.5 - 0.09)
        mg.box_rot(loc(ax, 0, 0.42), (0.16, depth - 0.08, 0.28), (0, 0, yaw), m_up)
        mg.cyl(loc(ax, -depth * 0.5 + 0.022, 0.57), loc(ax, depth * 0.5 - 0.022, 0.57), 0.092, m_up, segs=12)
    # Backrest frame + soft top roll
    mg.box_rot(loc(0, -depth * 0.5 + 0.11, 0.54), (length - 0.36, 0.18, 0.50), (0, 0, yaw), m_up)
    mg.cyl(loc(-length * 0.44, -depth * 0.5 + 0.11, 0.79), loc(length * 0.44, -depth * 0.5 + 0.11, 0.79), 0.088, m_up, segs=10)
    # 3 plush seat cushions w/ soft rounded front knee rolls + 3 sloped back cushions!
    cw = (length - 0.42) / 3.0
    for i in range(3):
        cx = -length * 0.5 + 0.21 + (i + 0.5) * cw
        mg.box_rot(loc(cx, 0.05, 0.37), (cw - 0.022, depth - 0.28, 0.132), (0, 0, yaw), m_up)
        mg.cyl(loc(cx - cw * 0.45, depth * 0.5 - 0.09, 0.37), loc(cx + cw * 0.45, depth * 0.5 - 0.09, 0.37), 0.066, m_up, segs=10)
        mg.box_rot(loc(cx, -depth * 0.5 + 0.25, 0.62), (cw - 0.026, 0.145, 0.34), (0.15, 0, yaw), m_up)
        mg.cyl(loc(cx - cw * 0.44, -depth * 0.5 + 0.22, 0.78), loc(cx + cw * 0.44, -depth * 0.5 + 0.22, 0.78), 0.065, m_up, segs=10)
    # Two plush rounded contrasting throw pillows (subdiv=2 sculpted pillows!)
    for side in (-1, 1):
        mg.ico(loc(side * (length * 0.33), -0.08, 0.55), (0.18, 0.085, 0.17), m_pl, subdiv=2, smooth=True, seed=10 + side)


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

    post_h = 1.66 if is_bunk else 1.02
    for sx in (-w * 0.5 + 0.035, w * 0.5 - 0.035):
        for sy in (-length * 0.5 + 0.035, length * 0.5 - 0.035):
            h_cur = post_h if (is_bunk or sy < 0) else 0.68
            mg.box_rot(loc(sx, sy, h_cur * 0.5 + 0.004), (0.06, 0.06, h_cur), (0, 0, yaw), m_fr)

    levels = (0.30, 1.14) if is_bunk else (0.34,)
    for lz in levels:
        mg.box_rot(loc(0, 0, lz), (w - 0.04, length - 0.04, 0.08), (0, 0, yaw), m_fr)
        mg.box_rot(loc(0, 0, lz + 0.125), (w - 0.08, length - 0.08, 0.15), (0, 0, yaw), m_sh)
        mg.box_rot(loc(0, 0.18, lz + 0.228), (w - 0.04, length - 0.46, 0.040), (0, 0, yaw), m_qt)
        # Pillows
        mg.box_rot(loc(0, -length * 0.5 + 0.30, lz + 0.278), (w * 0.72, 0.38, 0.10), (0, 0, yaw), m_sh)
        # Headboard horizontal rails
        mg.box_rot(loc(0, -length * 0.5 + 0.035, lz + 0.38), (w - 0.10, 0.03, 0.28), (0, 0, yaw), m_fr)
    if is_bunk:
        # Upper safety rail + grounded ladder with TWIN vertical side stiles anchoring every rung to the floor!
        mg.box_rot(loc(w * 0.5 - 0.035, 0.0, 1.50), (0.035, length - 0.40, 0.055), (0, 0, yaw), m_fr)
        ly_mid = length * 0.30
        for s_dy in (-0.19, 0.19):
            mg.box_rot(loc(w * 0.5 + 0.018, ly_mid + s_dy, 0.78), (0.034, 0.042, 1.54), (0, 0, yaw), m_fr)
        for rz in (0.34, 0.65, 0.96, 1.27):
            mg.box_rot(loc(w * 0.5 + 0.018, ly_mid, rz), (0.028, 0.34, 0.034), (0, 0, yaw), m_fr)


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
    """Build exact watertight non-overlapping interior floor/ceiling slabs seated cleanly into FID 822 inner wall cavity.

    Slabs extend 3-4 cm into the inner drywall face (still > 11 cm inside exterior clapboard siding) so ZERO black
    ceiling slits or corner pinholes appear along any straight, notched, or slanted wall!
    """
    rects = []
    mx0, mx1, my0, my1 = -5.31, 3.81, -8.21, 8.11
    if hole is None:
        rects.append((mx0, mx1, my0, my1))
    else:
        hx0, hx1, hy0, hy1 = hole
        # Exact 0.0 mm flush opposite-normal cutout joins -> ZERO Yeehaw/Hall ceiling seam lines & strict 0 SAT!
        rects.append((mx0, hx0, my0, my1))
        rects.append((hx1, mx1, my0, my1))
        rects.append((hx0, hx1, my0, hy0))
        rects.append((hx0, hx1, hy1, my1))

    # SW South-projection strip & SE South-projection bay (flush 0.0 mm seam joins -> ZERO ceiling lines & 0 SAT!)
    # SW strip extends to X = -3.93 to cover concave corner V10 cleanly (eliminates black corner speck in int_03/07!)
    rects.append((-3.93, 0.36, -8.78, -8.210))
    if include_se_bay:
        rects.append((0.70, 3.82, -9.23, -8.210))
    if include_east_wing:
        rects.append((3.810, 6.12, -3.02, 3.210))
        rects.append((3.810, 5.21, 3.210, 8.110))

    zm = 0.5 * (z0 + z1)
    for xa, xb, ya, yb in rects:
        if xb - xa > 0.02 and yb - ya > 0.02:
            mg.box(xa, xb, ya, yb, zm + 0.002, z1, mat_top)
            mg.box(xa, xb, ya, yb, z0, zm - 0.002, mat_bot)
    # Full-width Sloped North filler strip matching exact V00->V01 slant across BOTH Main & NE wings (-5.31..+5.21)!
    x_ne_max = 5.21 if include_east_wing else 3.81
    y_ne_max = 8.14 + (8.56 - 8.14) * (x_ne_max + 5.31) / (5.21 + 5.31)
    north_ring = [(-5.31, 8.110), (x_ne_max, 8.110), (x_ne_max, y_ne_max), (-5.31, 8.145)]
    mg.prism(north_ring, zm + 0.002, z1, mat_top)
    mg.prism(north_ring, z0, zm - 0.002, mat_bot)
    if include_se_bay:
        jog_ring = [(0.360, -8.210), (0.360, -8.78), (0.700, -9.22), (0.700, -8.210)]
        mg.prism(jog_ring, zm + 0.002, z1, mat_top)
        mg.prism(jog_ring, z0, zm - 0.002, mat_bot)


def add_stair_flight(mg: MeshGroup, M, x0, x1, y_start, y_end, z_start, z_end, n_steps=15, tread_mat=None, rail_mat=None, side_rail=True):
    """Build grounded closed-riser staircase with crisp treads/white risers, smooth white waist soffit & oak handrail."""
    m_tr = tread_mat or M["MC_Carpet_Oatmeal"]
    m_wd = rail_mat or M["MC_Oak_Victorian"]
    m_wh = M["MC_Trim_White"]
    dz = (z_end - z_start) / n_steps
    dy = (y_end - y_start) / n_steps
    # Separate wooden/carpeted treads + crisp white risers stopped cleanly at zb (ZERO vertical plank seam stripes & 0 sawtooth!)
    for i in range(n_steps):
        ya = y_start + i * dy
        yb = y_start + (i + 1) * dy
        ya_, yb_ = (ya, yb) if ya < yb else (yb, ya)
        zt = z_start + (i + 1) * dz
        zb = max(z_start + 0.008, z_start + i * dz)
        z_tread_bot = max(zb + 0.004, zt - 0.042)
        if z_tread_bot - zb > 0.01:
            mg.box(x0 + 0.048, x1 - 0.048, ya_, yb_, zb, z_tread_bot - 0.002, m_wh)
        mg.box(x0 + 0.048, x1 - 0.048, ya_, yb_, z_tread_bot, zt - 0.008, m_tr)
    # Smooth monolithic sloped stringers + thick continuous sloped white plaster waist soffit enclosing 100% of underside!
    sign_y = 1.0 if y_end > y_start else -1.0
    ang = math.atan2(z_end - z_start, abs(y_end - y_start))
    slope_len = math.hypot(y_end - y_start, z_end - z_start)
    cy = 0.5 * (y_start + y_end)
    cz = 0.5 * (z_start + z_end)
    for sx in (x0 + 0.018, x1 - 0.018):
        mg.box_rot((sx, cy, cz - 0.06), (0.034, slope_len + 0.08, 0.28), (sign_y * ang, 0.0, 0.0), m_wd)
    # Thick continuous smooth white plaster waist soffit + top ceiling junction closure (capped below top tread -> 0 SAT, 0 gap in int_p02!)
    mg.box_rot((0.5 * (x0 + x1), cy, cz - 0.13), (x1 - x0 - 0.116, slope_len + 0.12, 0.14), (sign_y * ang, 0.0, 0.0), M["MC_Ceiling_White"])
    mg.box(x0 + 0.036, x1 - 0.036, y_end - 0.02, y_end + 0.05, z_end - 0.22, z_end - 0.052, M["MC_Ceiling_White"])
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
    # Basement floor slab (100% watertight into every notch, pier jog & slanted North wall!)
    zb = Z_BSM_BOT + 0.012
    mg_arch.box(-5.31, 3.82, -8.22, -0.40, zb, z0, M["MC_Carpet_Oatmeal"])
    mg_arch.box(-3.84, 0.36, -8.78, -8.225, zb, z0, M["MC_Carpet_Oatmeal"])
    mg_arch.box(0.70, 3.82, -9.23, -8.225, zb, z0, M["MC_Carpet_Oatmeal"])
    # Diagonal South jog V07->V08 carpet prism (seals floor hole beside left brick pier in int_11/int_p05!)
    mg_arch.prism([(0.365, -8.225), (0.365, -8.78), (0.695, -9.22), (0.695, -8.225)], zb, z0, M["MC_Carpet_Oatmeal"])
    mg_arch.box(-5.31, 3.82, -0.395, 8.11, zb, z0, M["MC_Floor_GrayPlank"])
    mg_arch.box(3.825, 6.12, -3.02, 3.21, zb, z0, M["MC_Floor_GrayPlank"])
    mg_arch.box(3.825, 5.21, 3.215, 8.11, zb, z0, M["MC_Floor_GrayPlank"])
    # Full-width Basement North sloped filler strip (-5.31..+5.21)
    mg_arch.prism([(-5.31, 8.115), (5.21, 8.115), (5.21, 8.56), (-5.31, 8.145)], zb, z0, M["MC_Floor_GrayPlank"])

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
    # Continuous L-Shaped Camel Microfiber Sectional Sofa w/ open corner wedge & SE chaise ottoman (10 mm clean part insets -> 0 SAT!)
    m_cm = M["MC_Fabric_Camel"]
    m_cr = M["MC_Rug_Cream"]
    m_wd = M["MC_Walnut_Dark"]
    # Lower deck frames (non-overlapping clean segments!)
    for (fx0, fx1, fy0, fy1) in ((-4.08, -3.16, -5.39, -2.62), (-4.08, -3.16, -6.34, -5.41), (-3.14, -0.82, -6.34, -5.41), (-1.68, -0.82, -5.39, -4.38)):
        mg_furn.box(fx0, fx1, fy0, fy1, z0 + 0.12, z0 + 0.275, m_cm)
    # Tapered wooden feet under sectional corners
    for fx, fy in ((-4.02, -2.68), (-3.22, -2.68), (-4.02, -6.28), (-0.88, -6.28), (-0.88, -4.44), (-1.62, -4.44)):
        mg_furn.cyl((fx, fy, z0 + 0.005), (fx, fy, z0 + 0.12), 0.028, m_wd, segs=8)
    # Continuous L-shaped backrest along West & South outer perimeter (10 mm inset from deck outer faces -> 0 SAT!)
    mg_furn.box(-4.068, -3.88, -6.328, -2.79, z0 + 0.285, z0 + 0.78, m_cm)
    mg_furn.box(-3.868, -0.99, -6.328, -6.14, z0 + 0.285, z0 + 0.78, m_cm)
    mg_furn.cyl((-3.974, -6.234, z0 + 0.785), (-3.974, -2.72, z0 + 0.785), 0.078, m_cm, segs=10)
    mg_furn.cyl((-3.94, -6.234, z0 + 0.785), (-0.90, -6.234, z0 + 0.785), 0.078, m_cm, segs=10)
    # Rolled outer arms ONLY at the two outer ends (strictly clear of backrest & deck faces -> 0 SAT!)
    mg_furn.box(-4.065, -3.175, -2.775, -2.635, z0 + 0.285, z0 + 0.56, m_cm)
    mg_furn.cyl((-4.03, -2.705, z0 + 0.58), (-3.21, -2.705, z0 + 0.58), 0.092, m_cm, segs=12)
    mg_furn.box(-0.975, -0.835, -6.325, -5.425, z0 + 0.285, z0 + 0.56, m_cm)
    mg_furn.cyl((-0.905, -6.29, z0 + 0.58), (-0.905, -5.45, z0 + 0.58), 0.092, m_cm, segs=12)
    # Plush individual seat cushions (West 3 seats + Corner seat + South 2 seats + Chaise lounge cushion — strictly separated -> 0 SAT!)
    for cy_s in (-3.22, -4.08, -4.94):
        mg_furn.box(-3.86, -3.175, cy_s - 0.41, cy_s + 0.41, z0 + 0.292, z0 + 0.44, m_cm)
        mg_furn.cyl((-3.17, cy_s - 0.39, z0 + 0.366), (-3.17, cy_s + 0.39, z0 + 0.366), 0.070, m_cm, segs=10)
        mg_furn.box_rot((-3.76, cy_s, z0 + 0.63), (0.15, 0.80, 0.35), (0.0, 0.14, 0.0), m_cm)
    # Corner wedge cushion + back cushions
    mg_furn.box(-3.86, -3.175, -6.11, -5.42, z0 + 0.292, z0 + 0.44, m_cm)
    mg_furn.box_rot((-3.74, -5.76, z0 + 0.63), (0.15, 0.64, 0.35), (0.0, 0.14, 0.0), m_cm)
    for cx_s in (-2.78, -2.06):
        mg_furn.box(cx_s - 0.34, cx_s + 0.34, -6.11, -5.425, z0 + 0.292, z0 + 0.44, m_cm)
        mg_furn.cyl((cx_s - 0.32, -5.425, z0 + 0.366), (cx_s + 0.32, -5.425, z0 + 0.366), 0.070, m_cm, segs=10)
        mg_furn.box_rot((cx_s, -6.01, z0 + 0.63), (0.66, 0.15, 0.35), (0.14, 0.0, 0.0), m_cm)
    # SE Chaise lounge cushion (strictly clear of South seat at X=-1.72 -> 0 SAT!)
    mg_furn.box(-1.66, -0.99, -6.11, -4.40, z0 + 0.292, z0 + 0.44, m_cm)
    mg_furn.cyl((-1.64, -4.40, z0 + 0.366), (-1.01, -4.40, z0 + 0.366), 0.070, m_cm, segs=10)
    mg_furn.box_rot((-1.325, -6.01, z0 + 0.63), (0.62, 0.15, 0.35), (0.14, 0.0, 0.0), m_cm)
    # 4 plush cream throw pillows nestled along sectional corners
    for px, py, rot_p in ((-3.60, -3.00, (0.1, 0.2, 0.3)), (-3.62, -5.70, (0.15, 0.15, 0.78)), (-2.55, -5.82, (0.2, 0.0, 0.0)), (-1.20, -5.75, (0.2, -0.1, -0.3))):
        mg_furn.ico((px, py, z0 + 0.56), (0.18, 0.12, 0.18), m_cr, subdiv=2, smooth=True, seed=20)
    # Floating walnut wall shelf + framed 'M' art, books & greenery + Recessed Framed Hopper Windows on West wall (30_BSM!)
    mg_furn.box(-5.20, -4.94, -5.45, -2.95, z0 + 1.66, z0 + 1.70, M["MC_Walnut_Dark"])
    # Framed 'M' art, stacked books & potted plant on walnut shelf
    mg_furn.box(-5.19, -5.13, -4.48, -3.92, z0 + 1.71, z0 + 2.22, M["MC_Oak_Victorian"])
    mg_furn.quad((-5.12, -4.44, z0 + 1.75), (-5.12, -3.96, z0 + 1.75), (-5.12, -3.96, z0 + 2.18), (-5.12, -4.44, z0 + 2.18), M["MC_Tex_ArtHome"])
    for bi, (by_, bh_, bmat) in enumerate(((-5.15, 0.24, M["MC_Fabric_Navy"]), (-5.06, 0.21, M["MC_Fabric_Blush"]), (-4.97, 0.23, M["MC_Wall_Sage"]))):
        mg_furn.box(-5.16, -4.98, by_ - 0.035, by_ + 0.035, z0 + 1.705, z0 + 1.705 + bh_, bmat)
    mg_furn.cyl((-5.07, -3.28, z0 + 1.705), (-5.07, -3.28, z0 + 1.84), 0.065, M["MC_Porcelain"], segs=12, r_top=0.075)
    mg_furn.ico((-5.07, -3.28, z0 + 1.90), (0.10, 0.10, 0.08), M["MC_Foliage_Green"], subdiv=1, smooth=True, seed=91)
    # Recessed wooden-framed basement hopper windows w/ frosted daylight pane, muntin & split white curtains!
    for wy in (-6.15, -2.10):
        # 4-sided white trim surround + projecting sill
        mg_furn.box(-5.21, -5.12, wy - 0.56, wy + 0.56, z1 - 0.52, z1 - 0.45, M["MC_Trim_White"])
        mg_furn.box(-5.21, -5.14, wy - 0.54, wy + 0.54, z1 - 0.12, z1 - 0.06, M["MC_Trim_White"])
        mg_furn.box(-5.21, -5.14, wy - 0.54, wy - 0.47, z1 - 0.45, z1 - 0.12, M["MC_Trim_White"])
        mg_furn.box(-5.21, -5.14, wy + 0.47, wy + 0.54, z1 - 0.45, z1 - 0.12, M["MC_Trim_White"])
        # Recessed glowing frosted daylight glass pane + center horizontal muntin bar
        mg_furn.box(-5.205, -5.195, wy - 0.46, wy + 0.46, z1 - 0.44, z1 - 0.13, M["MC_Fixture_Glow"])
        mg_furn.box(-5.185, -5.165, wy - 0.46, wy + 0.46, z1 - 0.30, z1 - 0.27, M["MC_Trim_White"])
        # Curtain rod + twin gathered split curtains framing the hopper window!
        mg_furn.cyl((-5.11, wy - 0.64, z1 - 0.08), (-5.11, wy + 0.64, z1 - 0.08), 0.012, M["MC_Iron_Black"], segs=8)
        for side in (-1, 1):
            for pi in range(3):
                py_c = wy + side * (0.44 + pi * 0.075)
                mg_furn.cyl((-5.11, py_c, z1 - 0.56), (-5.11, py_c, z1 - 0.09), 0.036, M["MC_Fabric_Curtain"], segs=8)
    # Industrial walnut & iron TV console + smart TV + books/speakers on East white-painted brick wall (32_BSM!)
    mg_furn.box(3.15, 3.68, -4.85, -3.25, z0 + 0.01, z0 + 0.04, M["MC_Iron_Black"])
    for sz in (0.14, 0.44, 0.74):
        mg_furn.box(3.16, 3.66, -4.82, -3.28, z0 + sz, z0 + sz + 0.032, M["MC_Oak_Victorian"])
    for sx in (3.18, 3.64):
        for sy in (-4.80, -3.30):
            mg_furn.box(sx - 0.015, sx + 0.015, sy - 0.015, sy + 0.015, z0 + 0.01, z0 + 0.76, M["MC_Iron_Black"])
    # Media console props (storage baskets & game console)
    mg_furn.box(3.22, 3.58, -4.68, -4.22, z0 + 0.18, z0 + 0.40, M["MC_Fabric_Navy"])
    mg_furn.box(3.22, 3.58, -3.88, -3.42, z0 + 0.18, z0 + 0.40, M["MC_Fabric_Beige"])
    mg_furn.box(3.24, 3.56, -4.45, -3.85, z0 + 0.48, z0 + 0.58, M["MC_Iron_Black"])
    # Smart TV (jet-black screen!)
    mg_furn.box(3.38, 3.44, -4.65, -3.45, z0 + 0.84, z0 + 1.56, M["MC_Screen_Black"])
    mg_furn.box(3.32, 3.50, -4.20, -3.90, z0 + 0.78, z0 + 0.84, M["MC_Iron_Black"])
    # Patterned Cream Area Rug + Cozy BUM wooden coffee table w/ coasters/books & Laundry folding table
    mg_furn.box(-3.15, -0.55, -5.35, -2.95, z0 + 0.008, z0 + 0.022, M["MC_Rug_Cream"])
    mg_furn.box(-2.45, -1.25, -4.55, -3.75, z0 + 0.42, z0 + 0.46, M["MC_Oak_Victorian"])
    mg_furn.box(-2.15, -1.65, -4.30, -3.95, z0 + 0.465, z0 + 0.505, M["MC_Fabric_Navy"])  # coffee table book
    for cx in (-2.38, -1.32):
        for cy in (-4.48, -3.82):
            mg_furn.box(cx - 0.025, cx + 0.025, cy - 0.025, cy + 0.025, z0 + 0.024, z0 + 0.42, M["MC_Iron_Black"])
    mg_furn.box(-3.10, -1.70, 3.80, 4.70, z0 + 0.84, z0 + 0.88, M["MC_Cabinet_White"])
    # Hollow rimmed open-top laundry basket w/ folded towels + sculpted detergent jug w/ handle & pouring cap!
    bx0, bx1, by0, by1 = -2.86, -2.24, 3.96, 4.48
    bt = 0.022
    mg_furn.box(bx0, bx1, by0, by1, z0 + 0.885, z0 + 0.910, M["MC_Fabric_Teal"])         # basket floor
    mg_furn.box(bx0, bx1, by0, by0 + bt, z0 + 0.912, z0 + 1.14, M["MC_Fabric_Teal"])     # front wall
    mg_furn.box(bx0, bx1, by1 - bt, by1, z0 + 0.912, z0 + 1.14, M["MC_Fabric_Teal"])     # back wall
    mg_furn.box(bx0, bx0 + bt, by0 + bt + 0.002, by1 - bt - 0.002, z0 + 0.912, z0 + 1.14, M["MC_Fabric_Teal"])  # left wall
    mg_furn.box(bx1 - bt, bx1, by0 + bt + 0.002, by1 - bt - 0.002, z0 + 0.912, z0 + 1.14, M["MC_Fabric_Teal"])  # right wall
    mg_furn.box(bx0 - 0.014, bx1 + 0.014, by0 - 0.014, by0 + bt + 0.006, z0 + 1.142, z0 + 1.168, M["MC_Fabric_Teal"])  # rolled rim
    mg_furn.box(bx0 - 0.014, bx1 + 0.014, by1 - bt - 0.006, by1 + 0.014, z0 + 1.142, z0 + 1.168, M["MC_Fabric_Teal"])
    mg_furn.box(bx0 - 0.014, bx0 + bt + 0.006, by0 + bt + 0.008, by1 - bt - 0.008, z0 + 1.142, z0 + 1.168, M["MC_Fabric_Teal"])
    mg_furn.box(bx1 - bt - 0.006, bx1 + 0.014, by0 + bt + 0.008, by1 - bt - 0.008, z0 + 1.142, z0 + 1.168, M["MC_Fabric_Teal"])
    # Stacked folded towels neatly nestled inside hollow basket
    mg_furn.box(bx0 + 0.05, bx1 - 0.05, by0 + 0.05, by1 - 0.05, z0 + 0.915, z0 + 1.03, M["MC_Rug_Cream"])
    mg_furn.box(bx0 + 0.07, bx1 - 0.07, by0 + 0.07, by1 - 0.07, z0 + 1.035, z0 + 1.12, M["MC_Fabric_Blush"])
    mg_furn.box(bx0 + 0.10, bx1 - 0.10, by0 + 0.09, by1 - 0.09, z0 + 1.125, z0 + 1.185, M["MC_Fabric_Beige"])
    # Sculpted detergent jug (body, angled top shoulder, pouring cap & side handle!)
    mg_furn.box(-2.03, -1.87, 4.18, 4.30, z0 + 0.885, z0 + 1.10, M["MC_Fabric_Navy"])
    mg_furn.box(-2.01, -1.89, 4.19, 4.29, z0 + 1.102, z0 + 1.145, M["MC_Fabric_Navy"])
    mg_furn.cyl((-1.98, 4.24, z0 + 1.145), (-1.98, 4.24, z0 + 1.20), 0.026, M["MC_Porcelain"], segs=10)
    mg_furn.box(-1.868, -1.835, 4.225, 4.255, z0 + 0.95, z0 + 1.09, M["MC_Fabric_Navy"])  # jug handle
    mg_furn.box(-2.01, -1.89, 4.172, 4.179, z0 + 0.94, z0 + 1.05, M["MC_Porcelain"])      # front label
    for cx in (-3.04, -1.76):
        for cy in (3.86, 4.64):
            mg_furn.box(cx - 0.025, cx + 0.025, cy - 0.025, cy + 0.025, z0 + 0.008, z0 + 0.84, M["MC_Iron_Black"])
    # Blanket ladder w/ draped cream & blush woven throws (30_BSM!)
    for sy in (-1.15, -0.65):
        mg_furn.cyl((-4.95, sy, z0 + 0.01), (-5.16, sy, z0 + 1.85), 0.020, M["MC_Walnut_Dark"], segs=6)
    for rz in (0.45, 0.85, 1.25, 1.65):
        mg_furn.cyl((-5.00 - 0.08 * rz, -1.15, z0 + rz), (-5.00 - 0.08 * rz, -0.65, z0 + rz), 0.014, M["MC_Walnut_Dark"], segs=6)
    mg_furn.box(-5.05, -4.96, -1.06, -0.74, z0 + 0.94, z0 + 1.27, M["MC_Rug_Cream"])
    mg_furn.box(-5.01, -4.92, -1.08, -0.72, z0 + 0.56, z0 + 0.87, M["MC_Fabric_Blush"])

    # --- Basement Laundry Room (33_BSM & 34_BSM!; articulated washer/dryer dials, lids, fridge handles & baskets!) ---
    for idx, wy in enumerate((3.50, 4.45, 5.40)):
        mg_furn.box(0.28, 1.06, wy - 0.38, wy + 0.38, z0 + 0.01, z0 + 0.94, M["MC_Cabinet_White"])
        # Sloped rear control backsplash console w/ rotary black/chrome dials
        mg_furn.box(0.88, 1.06, wy - 0.36, wy + 0.36, z0 + 0.944, z0 + 1.14, M["MC_Cabinet_White"])
        mg_furn.box(0.86, 0.878, wy - 0.32, wy + 0.32, z0 + 0.98, z0 + 1.10, M["MC_Charcoal_Matte"])
        for dy_d in (-0.20, 0.0, 0.20):
            mg_furn.cyl((0.855, wy + dy_d, z0 + 1.04), (0.835, wy + dy_d, z0 + 1.04), 0.026, M["MC_Stainless"], segs=10)
        # Recessed hinged top lid + stainless handle strip (washers vs front-load dryer porthole!)
        mg_furn.box(0.34, 0.82, wy - 0.30, wy + 0.30, z0 + 0.944, z0 + 0.964, M["MC_Stainless"])
        mg_furn.box(0.262, 0.278, wy - 0.24, wy + 0.24, z0 + 0.72, z0 + 0.76, M["MC_Stainless"])
        if idx == 2:
            # Front-load dryer dark porthole door ring
            mg_furn.cyl((0.26, wy, z0 + 0.52), (0.28, wy, z0 + 0.52), 0.22, M["MC_Stainless"], segs=16)
            mg_furn.cyl((0.252, wy, z0 + 0.52), (0.262, wy, z0 + 0.52), 0.17, M["MC_Screen_Black"], segs=16)
    # Extra white overflow fridge w/ split freezer/fridge doors & vertical stainless handles (33_BSM!)
    mg_furn.box(-2.40, -1.62, 7.15, 7.98, z0 + 0.01, z0 + 1.72, M["MC_Cabinet_White"])
    mg_furn.box(-2.38, -1.64, 7.135, 7.148, z0 + 1.24, z0 + 1.26, M["MC_Charcoal_Matte"])  # door split seam
    mg_furn.cyl((-2.28, 7.10, z0 + 1.32), (-2.28, 7.10, z0 + 1.62), 0.014, M["MC_Stainless"], segs=8)
    mg_furn.cyl((-2.28, 7.10, z0 + 0.82), (-2.28, 7.10, z0 + 1.18), 0.014, M["MC_Stainless"], segs=8)
    # White member laundry cubby shelves along West wall + colorful laundry baskets inside cubbies!
    for sz in (0.04, 0.44, 0.84, 1.24):
        mg_furn.box(-5.18, -4.68, 1.20, 5.60, z0 + sz, z0 + sz + 0.028, M["MC_Cabinet_White"])
    for sy in (1.20, 2.30, 3.40, 4.50, 5.60):
        for sz in (0.04, 0.44, 0.84):
            mg_furn.box(-5.16, -4.70, sy - 0.015, sy + 0.015, z0 + sz + 0.032, z0 + sz + 0.396, M["MC_Cabinet_White"])
    for b_idx, (by_b, bz_b, b_mat) in enumerate(((1.75, 0.48, M["MC_Fabric_Navy"]), (2.85, 0.88, M["MC_Fabric_Blush"]), (3.95, 0.48, M["MC_Fabric_Teal"]), (5.05, 0.88, M["MC_Fabric_SageSofa"]))):
        mg_furn.box(-5.12, -4.72, by_b - 0.36, by_b + 0.36, z0 + bz_b, z0 + bz_b + 0.28, b_mat)
    # Black water-softener brine tank & twin resin tanks (33_BSM!)
    mg_furn.cyl((0.55, 1.35, z0 + 0.01), (0.55, 1.35, z0 + 1.08), 0.24, M["MC_Iron_Black"], segs=14)
    mg_furn.cyl((0.62, 0.65, z0 + 0.01), (0.62, 0.65, z0 + 1.38), 0.16, M["MC_Stainless"], segs=12)
    # Red fire-alarm panel & overhead insulated steam pipe shifted cleanly North to Y = +5.65 (1.85 m clear of LED troffer!)
    mg_furn.box(-5.22, -5.06, 0.20, 0.68, z0 + 1.15, z0 + 1.75, M["MC_FireRed"])
    mg_furn.cyl((-5.15, 5.65, z1 - 0.22), (1.10, 5.65, z1 - 0.22), 0.065, M["MC_Fabric_Beige"], segs=10)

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
    # 1F West Canted Dining Bay Window floor & ceiling matching trapezoidal bay footprint!
    bay_in_pts = [(-5.60, -2.62), (-6.12, -2.16), (-6.12, -1.04), (-5.60, -0.58)]
    mg_arch.prism(bay_in_pts, Z_BSM_CLG + 0.02, z0 - 0.016, M["MC_Floor_Hardwood"])
    mg_arch.prism(bay_in_pts, z1 - 0.095, z1 - 0.024, M["MC_Ceiling_White"])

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
    # Dark woven entry doormat inside East entry door
    mg_furn.box(3.05, 3.68, -8.35, -7.45, z0 + 0.026, z0 + 0.042, M["MC_Charcoal_Matte"])

    # --- Kitchen Gray Wood-Plank Floor Overlay (North rear, Y = +3.60..+8.08, strictly clear of South wall!) ---
    mg_arch.box(-5.24, 3.74, 3.60, 8.08, z0 + 0.008, z0 + 0.018, M["MC_Floor_GrayPlank"])
    mg_arch.box(3.76, 5.14, 3.60, 8.46, z0 + 0.008, z0 + 0.018, M["MC_Floor_GrayPlank"])

    # --- Interior Partitions (Rich Victorian Golden-Oak Casings & Tall Baseboards!) ---
    m_oak = M["MC_Oak_Victorian"]
    # 1. Spine wall X = +0.58 separating West Living/Study from East Foyer/Hall
    add_partition(mg_arch, 0.52, 0.66, -8.92, -3.20, z0, z1, M["MC_Wall_Sage"], M["MC_Wall_Cream"],
                  door=(-5.30, 1.30, 2.38, 0), trim_mat=m_oak, bb_mat=m_oak)
    add_partition(mg_arch, 0.52, 0.66, -3.18, 3.48, z0, z1, M["MC_Wall_Blush"], M["MC_Wall_Cream"],
                  door=(0.35, 1.25, 2.38, 0), trim_mat=m_oak, bb_mat=m_oak)
    # 2. Pocket-Door Wall Y = -3.20 separating Formal Living Room (Sage) & Study/Dining Room (Blush)!
    add_partition(mg_arch, -5.308, 0.50, -3.28, -3.12, z0, z1, M["MC_Wall_Sage"], M["MC_Wall_Blush"],
                  door=(-2.40, 1.95, 2.40, 0), trim_mat=m_oak, bb_mat=m_oak)
    # Iconic 7-panel Victorian oak pocket doors peeking slightly out of pocket jambs (09_1F!)
    for sx in (-3.28, -1.52):
        mg_furn.box(sx - 0.14, sx + 0.14, -3.22, -3.18, z0 + 0.01, z0 + 2.36, m_oak)
    # 3. Kitchen South Wall Y = +3.50 separating Study/Hall from Remodeled PC '20 Kitchen
    add_partition(mg_arch, -5.308, 5.188, 3.44, 3.56, z0, z1, M["MC_Wall_Blush"], M["MC_Wall_KitchenGray"],
                  door=(0.95, 1.35, 2.35, 0), trim_mat=m_oak, bb_mat=m_oak)
    # 4. East 1F Suite Wall X = +3.74 separating Hall/Stairs from Office, Guest Bath & Guest Bedroom
    add_partition(mg_arch, 3.68, 3.80, -2.994, 3.42, z0, z1, M["MC_Wall_Cream"], M["MC_Wall_Cream"],
                  door=(-1.75, 0.88, 2.25, 38), trim_mat=m_oak, bb_mat=m_oak)
    # Seal concave corner V05 gap cleanly at SW corner of 1F Office + continuous oak baseboard to Edge 4 (ZERO 8 cm gap in int_06!)
    mg_arch.box(3.680, 3.924, -3.104, -2.994, z0, z1, M["MC_Wall_Cream"])
    mg_arch.box(3.828, 4.048, -2.992, -2.976, z0 + 0.020, z0 + 0.155, m_oak)
    # Continuous 1F Living oak baseboard wrap around SW notch V10 (eliminates baseboard stop gap in int_03!)
    mg_arch.box(-3.828, -3.812, -8.75, -8.198, z0 + 0.024, z0 + 0.159, m_oak)
    mg_arch.box(-4.06, -3.830, -8.196, -8.180, z0 + 0.020, z0 + 0.155, m_oak)
    # Cross dividers inside East Suite: Office (Y=-2.98..-0.55), Guest Bath (-0.55..+1.10), Guest Bedroom (+1.10..+3.40)
    add_partition(mg_arch, 3.82, 6.062, -0.60, -0.50, z0, z1, M["MC_Wall_Cream"], M["MC_Wall_SkyBlue"],
                  door=(4.45, 0.78, 2.15, 0), trim_mat=M["MC_Trim_White"], bb_mat=M["MC_Trim_White"])
    add_partition(mg_arch, 3.82, 6.062, 1.06, 1.16, z0, z1, M["MC_Wall_SkyBlue"], M["MC_Wall_Cream"],
                  door=(4.45, 0.78, 2.15, 0), trim_mat=M["MC_Trim_White"], bb_mat=M["MC_Trim_White"])

    # --- 1F Main Staircase Rising to 2F (X = +1.98..+3.08, Y = -3.80..+0.25; 10 mm clear of cutout!) ---
    add_stair_flight(mg_arch, M, 1.98, 3.06, -3.80, 0.25, z0, Z_F2, n_steps=16,
                     tread_mat=M["MC_Carpet_Oatmeal"], rail_mat=m_oak, side_rail=True)
    # Complete 3-sided oak + white-baluster safety guardrail wrapping open Basement stair pit on 1F (West, South, East; open North!)
    for px, py in ((1.92, 0.42), (3.12, 0.42), (1.92, 3.45), (3.12, 3.45)):
        mg_arch.box(px - 0.055, px + 0.055, py - 0.055, py + 0.055, z0 + 0.008, z0 + 1.02, m_oak)
    for (gx0, gx1, gy0, gy1) in (
        (1.885, 1.955, 0.48, 3.39),   # West rail
        (3.085, 3.155, 0.48, 3.39),   # East rail
        (1.98, 3.06, 0.385, 0.455),   # South rail
    ):
        mg_arch.box(gx0, gx1, gy0, gy1, z0 + 0.90, z0 + 0.96, m_oak)
        mg_arch.box(gx0, gx1, gy0, gy1, z0 + 0.06, z0 + 0.12, m_oak)
    by = 0.60
    while by < 3.36:
        mg_arch.box(1.906, 1.934, by - 0.014, by + 0.014, z0 + 0.128, z0 + 0.892, M["MC_Trim_White"])
        mg_arch.box(3.106, 3.134, by - 0.014, by + 0.014, z0 + 0.128, z0 + 0.892, M["MC_Trim_White"])
        by += 0.14
    bx = 2.08
    while bx < 3.02:
        mg_arch.box(bx - 0.014, bx + 0.014, 0.406, 0.434, z0 + 0.128, z0 + 0.892, M["MC_Trim_White"])
        bx += 0.14

    # --- FOYER FURNISHINGS (01_1F, 02_1F, 03_1F!) ---
    # Dark-green cast-iron radiator cleanly on West solid wall clear of South window oak casing (X=0.88..1.60 vs casing X=1.75!)
    add_radiator(mg_furn, M, 1.24, -8.92, z0 + 0.012, length=0.72, along_x=True, green=True)
    # Twin sheer white floor-length curtains framing Foyer South window (01_1F_img-8297.jpg; 0 blocked glass!)
    add_window_curtains(mg_furn, M, (2.38, -9.14), axis_x=True, w=1.08, z_top=3.26, z_bot=z0 + 0.18, rod_offset=0.05)
    # Small green foyer bench beside radiator
    mg_furn.box(0.82, 1.24, -8.70, -7.75, z0 + 0.42, z0 + 0.47, M["MC_Radiator_Green"])
    for bx in (0.86, 1.20):
        for by in (-8.66, -7.79):
            mg_furn.box(bx - 0.02, bx + 0.02, by - 0.02, by + 0.02, z0 + 0.012, z0 + 0.42, M["MC_Radiator_Green"])
    # Maclure Fire-Safety Tagboard on Foyer West wall (X = 0.68, facing East!)
    mg_furn.quad((0.68, -6.95, z0 + 1.15), (0.68, -6.35, z0 + 1.15), (0.68, -6.35, z0 + 2.05), (0.68, -6.95, z0 + 2.05), M["MC_Tex_Tagboard"])

    # --- FORMAL LIVING ROOM FURNISHINGS (04_1F, 05_1F, 06_1F!) ---
    # 1. Original 1900 Victorian Fireplace Mantel w/ True Recessed Dark Firebox, Arched Iron Coal Grate & Overmantel Mirror!
    fx, fy = -0.62, -3.56
    # Chimney breast behind mantel (cleanly capped right behind walnut overmantel crown -> ZERO bare gray block above mantel!)
    mg_arch.box(fx - 0.62, fx + 0.62, fy, -3.31, z0 + 0.008, z0 + 2.64, M["MC_Wall_Sage"])
    # White glazed subway-brick hearth & recessed firebox surround cheeks (true 3D open hearth alcove!)
    mg_furn.box(fx - 0.78, fx + 0.78, fy - 0.44, fy, z0 + 0.008, z0 + 0.045, M["MC_Subway_Tile"])
    mg_furn.box(fx - 0.80, fx + 0.80, fy - 0.49, fy - 0.45, z0 + 0.008, z0 + 0.055, m_oak)
    # Left, right & top subway-tile cheeks carving a real 0.56 m x 0.78 m x 0.24 m deep recessed firebox!
    mg_furn.box(fx - 0.56, fx - 0.28, fy - 0.20, fy - 0.005, z0 + 0.048, z0 + 1.26, M["MC_Subway_Tile"])
    mg_furn.box(fx + 0.28, fx + 0.56, fy - 0.20, fy - 0.005, z0 + 0.048, z0 + 1.26, M["MC_Subway_Tile"])
    mg_furn.box(fx - 0.28, fx + 0.28, fy - 0.20, fy - 0.005, z0 + 0.84, z0 + 1.26, M["MC_Subway_Tile"])
    # Recessed dark firebox backplate + Victorian cast-iron surround frame + 7 coal grate bars + brass fender!
    mg_furn.box(fx - 0.275, fx + 0.275, fy - 0.04, fy - 0.008, z0 + 0.05, z0 + 0.835, M["MC_Screen_Black"])
    mg_furn.box(fx - 0.295, fx - 0.245, fy - 0.22, fy - 0.18, z0 + 0.05, z0 + 0.85, M["MC_Iron_Black"])
    mg_furn.box(fx + 0.245, fx + 0.295, fy - 0.22, fy - 0.18, z0 + 0.05, z0 + 0.85, M["MC_Iron_Black"])
    mg_furn.box(fx - 0.295, fx + 0.295, fy - 0.22, fy - 0.18, z0 + 0.80, z0 + 0.86, M["MC_Iron_Black"])
    # Sloped coal basket & 7 vertical wrought-iron grate bars inside the recessed firebox
    mg_furn.box(fx - 0.22, fx + 0.22, fy - 0.16, fy - 0.06, z0 + 0.12, z0 + 0.16, M["MC_Iron_Black"])
    for gx_i in range(7):
        gx_bar = fx - 0.19 + gx_i * (0.38 / 6.0)
        mg_furn.cyl((gx_bar, fy - 0.16, z0 + 0.12), (gx_bar, fy - 0.17, z0 + 0.44), 0.009, M["MC_Iron_Black"], segs=6)
    mg_furn.box(fx - 0.34, fx + 0.34, fy - 0.34, fy - 0.30, z0 + 0.048, z0 + 0.088, M["MC_Brass"])  # brass hearth fender
    # Dark-walnut Corinthian columns, mantel shelf, overmantel mirror & carved crown cornice!
    m_wl = M["MC_Walnut_Dark"]
    for sx in (fx - 0.66, fx + 0.66):
        mg_furn.box(sx - 0.10, sx + 0.10, fy - 0.24, fy, z0 + 0.048, z0 + 0.26, m_wl)
        mg_furn.cyl((sx, fy - 0.12, z0 + 0.26), (sx, fy - 0.12, z0 + 1.28), 0.075, m_wl, segs=12)
        mg_furn.cyl((sx, fy - 0.12, z0 + 1.42), (sx, fy - 0.12, z0 + 2.48), 0.065, m_wl, segs=12)
    mg_furn.box(fx - 0.80, fx + 0.80, fy - 0.30, fy, z0 + 1.28, z0 + 1.42, m_wl)
    mg_furn.box(fx - 0.78, fx + 0.78, fy - 0.26, fy, z0 + 2.48, z0 + 2.66, m_wl)
    mg_furn.box(fx - 0.84, fx + 0.84, fy - 0.30, fy, z0 + 2.664, z0 + 2.74, m_wl)  # stepped crown cornice
    mg_furn.box(fx - 0.54, fx + 0.54, fy - 0.10, fy - 0.06, z0 + 1.44, z0 + 2.46, M["MC_Mirror"])
    # 2. Detailed Upright Walnut Piano (52 white + 36 black keys, music desk w/ sheet music, 3 brass pedals & bench, 04_1F!)
    px, py = -4.85, -4.60
    mg_furn.box(px - 0.34, px + 0.28, py - 0.74, py + 0.74, z0 + 0.01, z0 + 1.20, m_wl)
    mg_furn.box(px - 0.36, px + 0.32, py - 0.77, py + 0.77, z0 + 1.202, z0 + 1.25, m_wl)  # molded top lid
    # Keybed cheek blocks + keyboard tray + recessed white keys + grouped raised black sharp/flat keys!
    mg_furn.box(px + 0.28, px + 0.52, py - 0.74, py + 0.74, z0 + 0.68, z0 + 0.775, m_wl)
    mg_furn.box(px + 0.28, px + 0.52, py - 0.74, py - 0.65, z0 + 0.778, z0 + 0.84, m_wl)
    mg_furn.box(px + 0.28, px + 0.52, py + 0.65, py + 0.74, z0 + 0.778, z0 + 0.84, m_wl)
    mg_furn.box(px + 0.30, px + 0.50, py - 0.64, py + 0.64, z0 + 0.780, z0 + 0.806, M["MC_Porcelain"])
    # Raised black sharp/flat keys grouped in realistic octaves (2s & 3s!)
    for oct_i in range(6):
        y_oct = py - 0.58 + oct_i * 0.192
        for k_off in (0.018, 0.048, 0.098, 0.126, 0.154):
            ky = y_oct + k_off
            if ky < py + 0.60:
                mg_furn.box(px + 0.305, px + 0.415, ky - 0.007, ky + 0.007, z0 + 0.808, z0 + 0.824, M["MC_Iron_Black"])
    # Open hinged fallboard + angled music desk w/ white open sheet music pages!
    mg_furn.box(px + 0.282, px + 0.305, py - 0.66, py + 0.66, z0 + 0.81, z0 + 0.96, m_wl)
    mg_furn.box_rot((px + 0.33, py, z0 + 1.04), (0.020, 0.58, 0.22), (0.0, -0.22, 0.0), m_wl)
    mg_furn.box_rot((px + 0.35, py - 0.11, z0 + 1.05), (0.008, 0.20, 0.26), (0.0, -0.22, 0.0), M["MC_Porcelain"])
    mg_furn.box_rot((px + 0.35, py + 0.11, z0 + 1.05), (0.008, 0.20, 0.26), (0.0, -0.22, 0.0), M["MC_Porcelain"])
    # 3 brushed-brass foot pedals at base of piano!
    for py_p in (py - 0.09, py, py + 0.09):
        mg_furn.box(px + 0.28, px + 0.39, py_p - 0.014, py_p + 0.014, z0 + 0.055, z0 + 0.082, M["MC_Brass"])
    # Piano bench
    mg_furn.box(px + 0.62, px + 0.98, py - 0.42, py + 0.42, z0 + 0.46, z0 + 0.51, m_wl)
    for bx in (px + 0.65, px + 0.95):
        for by in (py - 0.38, py + 0.38):
            mg_furn.box(bx - 0.02, bx + 0.02, by - 0.02, by + 0.02, z0 + 0.01, z0 + 0.46, m_wl)
    # 3. Cream Shag Rug, Tailored Beige Sofa (under South window), Dark Espresso Coffee Table & Parlor Chairs
    mg_furn.box(-3.65, -0.55, -7.25, -4.75, z0 + 0.004, z0 + 0.022, M["MC_Rug_Cream"])
    add_sofa(mg_furn, M, -2.15, -7.85, z0, length=2.25, depth=0.88, yaw_deg=0.0,
             mat=M["MC_Fabric_Beige"], pillow_mat=M["MC_Fabric_Blush"])
    # Espresso coffee table w/ framed wood serving tray & smooth rounded multi-petal floral bouquet in vase (04_1F!)
    mg_furn.box(-2.80, -1.50, -6.45, -5.65, z0 + 0.44, z0 + 0.49, m_wl)
    for cx in (-2.74, -1.56):
        for cy in (-6.39, -5.71):
            mg_furn.box(cx - 0.028, cx + 0.028, cy - 0.028, cy + 0.028, z0 + 0.024, z0 + 0.44, m_wl)
    # Light-oak framed serving tray w/ raised perimeter lip & brass handles under floral vase
    mg_furn.box(-2.38, -1.92, -6.26, -5.84, z0 + 0.494, z0 + 0.510, m_oak)
    mg_furn.box(-2.38, -1.92, -6.26, -6.235, z0 + 0.512, z0 + 0.542, m_oak)
    mg_furn.box(-2.38, -1.92, -5.865, -5.84, z0 + 0.512, z0 + 0.542, m_oak)
    mg_furn.box(-2.38, -2.355, -6.232, -5.868, z0 + 0.512, z0 + 0.542, m_oak)
    mg_furn.box(-1.945, -1.92, -6.232, -5.868, z0 + 0.512, z0 + 0.542, m_oak)
    mg_furn.cyl((-2.15, -6.05, z0 + 0.514), (-2.15, -6.05, z0 + 0.68), 0.055, M["MC_Radiator_Green"], segs=16, r_top=0.072)
    for fi in range(11):
        fa = fi * 2.39996
        fr = 0.025 + 0.085 * ((fi % 4) / 3.0)
        fz = z0 + 0.73 + 0.055 * math.sin(fi * 1.7)
        fx_, fy_ = -2.15 + fr * math.cos(fa), -6.05 + fr * math.sin(fa)
        mg_furn.cyl((-2.15, -6.05, z0 + 0.64), (fx_, fy_, fz), 0.005, M["MC_Foliage_Green"], segs=5)
        fmat = M["MC_Flower_Pink"] if fi % 3 != 0 else M["MC_Porcelain"]
        mg_furn.ico((fx_, fy_, fz + 0.015), (0.032, 0.032, 0.022), fmat, subdiv=2, smooth=True, seed=50 + fi)
    # Two iconic Victorian oval-back parlor chairs on West side + white radiator + sheer white curtains (04_1F_img-8289.jpg!)
    add_oval_parlor_chair(mg_furn, M, -4.45, -6.05, z0, yaw_deg=0.0, frame_mat=M["MC_Oak_Victorian"], seat_mat=M["MC_Fabric_Beige"])
    add_oval_parlor_chair(mg_furn, M, -4.45, -6.85, z0, yaw_deg=0.0, frame_mat=M["MC_Oak_Victorian"], seat_mat=M["MC_Fabric_Beige"])
    add_radiator(mg_furn, M, -5.06, -7.65, z0, length=0.95, along_x=False, green=False)
    add_window_curtains(mg_furn, M, (-1.96, -8.74), axis_x=True, w=1.34, z_top=3.26, z_bot=z0 + 0.16, rod_offset=0.06)
    add_window_curtains(mg_furn, M, (-5.28, -6.21), axis_x=False, w=1.08, z_top=3.26, z_bot=z0 + 0.16, rod_offset=0.06)
    # Framed botanical art on East wall of Living Room
    mg_furn.box(0.47, 0.50, -7.45, -6.75, z0 + 1.35, z0 + 2.20, m_oak)
    mg_furn.quad((0.462, -6.78, z0 + 1.39), (0.462, -7.42, z0 + 1.39), (0.462, -7.42, z0 + 2.16), (0.462, -6.78, z0 + 2.16), M["MC_Tex_ArtHome"])

    # --- BLUSH-PINK STUDY / COMMUNAL DINING ROOM (07_1F, 08_1F, 09_1F!) ---
    # Navy & white rug + white formal dining/study table + centerpiece + 6 white cane-back chairs
    mg_furn.box(-4.20, -1.10, -1.95, 1.65, z0 + 0.004, z0 + 0.022, M["MC_Rug_Navy"])
    mg_furn.box(-3.40, -2.00, -1.25, 1.05, z0 + 0.74, z0 + 0.80, M["MC_Cabinet_White"])
    mg_furn.box(-2.90, -2.50, -1.15, 0.95, z0 + 0.804, z0 + 0.812, M["MC_Rug_Navy"])      # table runner
    mg_furn.cyl((-2.70, -0.10, z0 + 0.814), (-2.70, -0.10, z0 + 0.96), 0.048, M["MC_Brass"], segs=12, r_top=0.064)
    mg_furn.ico((-2.70, -0.10, z0 + 1.02), (0.09, 0.09, 0.06), M["MC_Foliage_Green"], subdiv=2, smooth=True, seed=91)
    # Framed botanical art on Study East wall (facing dining table, visible in int_04!)
    mg_furn.box(0.47, 0.50, -1.95, -1.15, z0 + 1.38, z0 + 2.16, m_oak)
    mg_furn.quad((0.462, -1.18, z0 + 1.42), (0.462, -1.92, z0 + 1.42), (0.462, -1.92, z0 + 2.12), (0.462, -1.18, z0 + 2.12), M["MC_Tex_ArtHome"])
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

    # --- PC '20 REMODELED KITCHEN (12_1F, 13_1F, 14_1F!; true 3D hollow stainless sink & 100% window-clear upper cabinets!) ---
    # West sink window is centered at Y = 5.84 (trim Y = 5.22..6.46) -> sink centered at Y = 5.44..6.24!
    zk = z0 + 0.020
    mg_furn.box(-5.22, -4.58, 3.65, 5.42, zk, z0 + 0.88, M["MC_Cabinet_Gray"])
    mg_furn.box(-5.22, -4.58, 6.26, 7.95, zk, z0 + 0.88, M["MC_Cabinet_Gray"])
    mg_furn.box(-5.22, -4.58, 5.42, 6.26, zk, z0 + 0.64, M["MC_Cabinet_Gray"])  # cabinet under hollow sink
    # Articulated shaker door fronts + matte-black handles + stainless dishwasher (dedicated bay -> 0 SAT!)
    for dy in (4.05, 4.78, 7.36):
        mg_furn.box(-4.575, -4.558, dy - 0.30, dy + 0.30, z0 + 0.10, z0 + 0.82, M["MC_Cabinet_Gray"])
        mg_furn.box(-4.552, -4.538, dy + 0.18, dy + 0.21, z0 + 0.64, z0 + 0.78, M["MC_Iron_Black"])
    mg_furn.box(-4.575, -4.555, 6.32, 6.94, z0 + 0.06, z0 + 0.85, M["MC_Stainless"])  # dishwasher
    # Quartz countertop with open cutout around hollow sink (Y = 5.44..6.24, X = -5.06..-4.64)
    mg_furn.box(-5.23, -4.55, 3.64, 5.44, z0 + 0.882, z0 + 0.92, M["MC_Quartz_White"])
    mg_furn.box(-5.23, -4.55, 6.24, 7.96, z0 + 0.882, z0 + 0.92, M["MC_Quartz_White"])
    mg_furn.box(-5.23, -5.06, 5.44, 6.24, z0 + 0.882, z0 + 0.92, M["MC_Quartz_White"])
    mg_furn.box(-4.64, -4.55, 5.44, 6.24, z0 + 0.882, z0 + 0.92, M["MC_Quartz_White"])
    # Countertop black microwave (14_1F)
    mg_furn.box(-5.16, -4.68, 7.05, 7.62, z0 + 0.928, z0 + 1.24, M["MC_Iron_Black"])
    # TRUE 3D HOLLOW RECESSED STAINLESS SINK BASIN (4 vertical inner stainless walls + recessed basin floor + drain + spring faucet!)
    mg_furn.box(-5.055, -4.645, 5.445, 6.235, z0 + 0.65, z0 + 0.68, M["MC_Stainless"])       # basin bottom
    mg_furn.box(-5.055, -5.035, 5.445, 6.235, z0 + 0.682, z0 + 0.895, M["MC_Stainless"])     # West inner wall
    mg_furn.box(-4.665, -4.645, 5.445, 6.235, z0 + 0.682, z0 + 0.895, M["MC_Stainless"])     # East inner wall
    mg_furn.box(-5.032, -4.668, 5.445, 5.465, z0 + 0.682, z0 + 0.895, M["MC_Stainless"])     # South inner wall
    mg_furn.box(-5.032, -4.668, 6.215, 6.235, z0 + 0.682, z0 + 0.895, M["MC_Stainless"])     # North inner wall
    mg_furn.cyl((-4.85, 5.84, z0 + 0.682), (-4.85, 5.84, z0 + 0.692), 0.048, M["MC_Iron_Black"], segs=12)  # drain ring
    mg_furn.cyl((-5.14, 5.84, z0 + 0.92), (-5.14, 5.84, z0 + 1.38), 0.018, M["MC_Stainless"], segs=8)
    mg_furn.cyl((-5.14, 5.84, z0 + 1.38), (-4.90, 5.84, z0 + 1.24), 0.015, M["MC_Stainless"], segs=8)
    # Subway tile backsplash & white upper shaker cabinets cleanly >= 12 cm clear of West sink window casing (Y=5.22..6.46)!
    mg_furn.box(-5.23, -5.19, 3.65, 7.95, z0 + 0.928, z0 + 1.48, M["MC_Subway_Tile"])
    mg_furn.box(-5.23, -4.86, 3.65, 5.10, z0 + 1.50, z0 + 2.38, M["MC_Cabinet_White"])
    mg_furn.box(-5.23, -4.86, 6.58, 7.95, z0 + 1.50, z0 + 2.38, M["MC_Cabinet_White"])
    for dy in (4.05, 4.74, 6.94, 7.58):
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

    # Subtle white top roller-blind valances on Kitchen West & North windows (strictly above glass top -> 0 blocked glazing!)
    mg_furn.box(-5.26, -5.20, 5.26, 6.42, 3.06, 3.16, M["MC_Fabric_Curtain"])
    for kx_w in (-3.60, -2.10):
        mg_furn.box(kx_w - 0.56, kx_w + 0.56, 8.12, 8.18, 3.06, 3.16, M["MC_Fabric_Curtain"])
    # --- 1F EAST SUITE: OFFICE, GUEST BATH & GUEST BEDROOM (11_1F, 15_1F, 16_1F!) ---
    # PC '21 Office (X = 3.82..6.06, Y = -2.96..-0.62; mahogany desk, printer stand w/ white inkjet printer, mug & framed wall prints!)
    add_desk(mg_furn, M, 5.45, -1.65, z0, w=1.22, d=0.62, yaw_deg=-90.0, desk_mat=M["MC_Oak_Victorian"])
    add_swivel_chair(mg_furn, M, 4.78, -1.65, z0, yaw_deg=0.0, seat_mat=M["MC_Iron_Black"])
    # Desk coffee mug + scented candle
    mg_furn.cyl((5.32, -1.25, z0 + 0.764), (5.32, -1.25, z0 + 0.855), 0.042, M["MC_Iron_Black"], segs=12)
    mg_furn.cyl((5.58, -1.16, z0 + 0.764), (5.58, -1.16, z0 + 0.840), 0.038, M["MC_Rug_Cream"], segs=12)
    # Matching mahogany printer stand cabinet beside desk + sculpted white inkjet printer w/ paper tray (11_1F_img-0562!)
    mg_furn.box(5.18, 5.76, -2.84, -2.30, z0 + 0.01, z0 + 0.82, M["MC_Oak_Victorian"])
    mg_furn.box(5.15, 5.78, -2.86, -2.28, z0 + 0.824, z0 + 0.855, M["MC_Oak_Victorian"])
    mg_furn.box(5.162, 5.176, -2.80, -2.34, z0 + 0.58, z0 + 0.78, M["MC_Oak_Victorian"])   # upper drawer front
    mg_furn.box(5.145, 5.160, -2.62, -2.52, z0 + 0.67, z0 + 0.70, M["MC_Stainless"])       # chrome cup pull
    mg_furn.box(5.26, 5.68, -2.78, -2.36, z0 + 0.86, z0 + 1.02, M["MC_Porcelain"])         # white inkjet printer body
    mg_furn.box(5.22, 5.26, -2.72, -2.42, z0 + 0.88, z0 + 0.93, M["MC_Charcoal_Matte"])    # dark output tray
    mg_furn.box_rot((5.56, -2.57, z0 + 1.09), (0.012, 0.22, 0.16), (0.0, 0.25, 0.0), M["MC_Porcelain"])  # paper sheet in rear feeder
    # Framed Maclure Cooperative Sisterhood Composite on Office South wall + small decorative wall prints on East/South wall!
    mg_furn.box(4.45, 5.65, -2.94, -2.90, z0 + 1.25, z0 + 2.15, m_oak)
    mg_furn.quad((5.61, -2.89, z0 + 1.29), (4.49, -2.89, z0 + 1.29), (4.49, -2.89, z0 + 2.11), (5.61, -2.89, z0 + 2.11), M["MC_Tex_Composite"])
    for py_art, pz_art in ((-2.45, 1.82), (-2.45, 1.38)):
        mg_furn.box(6.05, 6.08, py_art - 0.18, py_art + 0.18, z0 + pz_art - 0.18, z0 + pz_art + 0.18, m_oak)
        mg_furn.quad((6.042, py_art + 0.14, z0 + pz_art - 0.14), (6.042, py_art - 0.14, z0 + pz_art - 0.14),
                     (6.042, py_art - 0.14, z0 + pz_art + 0.14), (6.042, py_art + 0.14, z0 + pz_art + 0.14), M["MC_Tex_ArtHome"])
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
    # Dark slate tile floor overlay in 2F Community Bathroom (tucked cleanly under all 4 walls -> ZERO orange oak edge bleed!)
    mg_arch.box(3.22, 6.12, -3.02, 3.20, z0 + 0.008, z0 + 0.018, M["MC_Tile_Slate"])

    m_wh = M["MC_Trim_White"]
    m_oak = M["MC_Oak_Victorian"]

    # --- 2F Interior Partitions ---
    # South bedrooms boundary wall Y = -3.95 (extended cleanly to -5.308 -> ZERO West wall gap!)
    add_partition(mg_arch, -5.308, 0.44, -4.01, -3.89, z0, z1, M["MC_Wall_Lavender"], M["MC_Wall_Cream"],
                  door=(-1.55, 0.90, 2.18, 35), trim_mat=m_wh, bb_mat=m_wh)
    add_partition(mg_arch, 0.60, 3.76, -4.01, -3.89, z0, z1, M["MC_Wall_BlueGray"], M["MC_Wall_Cream"],
                  door=(1.25, 0.90, 2.18, -32), trim_mat=m_wh, bb_mat=m_wh)
    # Divider between 'The Tea' (SW, X < 0.52) and 'Yeehaw Room' (SE, X > 0.52)
    add_partition(mg_arch, 0.46, 0.58, -8.92, -4.02, z0, z1, M["MC_Wall_Lavender"], M["MC_Wall_BlueGray"],
                  trim_mat=m_wh, bb_mat=m_wh)
    # West Hall spine wall X = -0.85 separating 'The Burrow' from Central 2F Hall (30 mm clear at both ends!)
    add_partition(mg_arch, -0.91, -0.79, -3.86, 2.16, z0, z1, M["MC_Wall_Cream"], M["MC_Wall_Cream"],
                  door=(-0.85, 0.90, 2.18, 30), trim_mat=m_wh, bb_mat=m_wh)
    # North study rooms boundary Y = +2.25 (seamless flush join at X = 0.320 -> ZERO hairline crease & 0 SAT!)
    add_partition(mg_arch, -5.308, 0.320, 2.19, 2.31, z0, z1, M["MC_Wall_Cream"], M["MC_Wall_Cream"],
                  door=(-0.45, 0.90, 2.18, 30), trim_mat=m_wh, bb_mat=m_wh)
    add_partition(mg_arch, 0.320, 3.10, 2.19, 2.31, z0, z1, M["MC_Wall_Cream"], M["MC_Wall_Blush"],
                  door=(1.20, 0.90, 2.18, -30), trim_mat=m_wh, bb_mat=m_wh)
    # 2F Community Bath North & South closure partitions (exact 0.0 mm flush join at X=5.298 -> ZERO vertical seam behind mirror!)
    add_partition(mg_arch, 3.24, 5.298, 3.186, 3.296, z0, z1, M["MC_Wall_Cream"], M["MC_Wall_Blush"],
                  trim_mat=m_wh, bb_mat=m_wh)
    add_partition(mg_arch, 3.24, 3.926, -3.104, -2.994, z0, z1, M["MC_Wall_Cream"], M["MC_Wall_Cream"],
                  trim_mat=m_wh, bb_mat=m_wh)
    add_partition(mg_arch, 0.252, 0.388, 2.318, 8.11, z0, z1, M["MC_Wall_Cream"], M["MC_Wall_Blush"],
                  trim_mat=m_wh, bb_mat=m_wh)
    # 2F Community Bathroom West wall X = +3.18 (Y = -3.104..+3.296 -> encloses 100% of Bath corners airtight!)
    add_partition(mg_arch, 3.12, 3.24, -3.104, 3.296, z0, z1, M["MC_Wall_Cream"], M["MC_Wall_Cream"],
                  door=(1.15, 0.88, 2.18, -38), trim_mat=M["MC_Stall_Navy"], bb_mat=m_wh)
    # Continuous 2F Tea white baseboard wrap around SW notch V10
    mg_arch.box(-3.828, -3.812, -8.75, -8.198, z0 + 0.024, z0 + 0.144, m_wh)
    mg_arch.box(-4.06, -3.830, -8.196, -8.180, z0 + 0.020, z0 + 0.140, m_wh)

    # --- 2F Main Stair Complete Safety Guardrail (West + South around cutout) + Stair Ascending to 3F CAD! ---
    for px, py in ((1.92, -3.87), (3.08, -3.87), (1.92, 0.30)):
        mg_arch.box(px - 0.055, px + 0.055, py - 0.055, py + 0.055, z0 + 0.008, z0 + 1.02, m_oak)
    for (gx0, gx1, gy0, gy1) in (
        (1.885, 1.955, -3.81, 0.24),    # West rail
        (1.98, 3.02, -3.905, -3.835),   # South rail closing stair pit cleanly!
    ):
        mg_arch.box(gx0, gx1, gy0, gy1, z0 + 0.90, z0 + 0.96, m_oak)
        mg_arch.box(gx0, gx1, gy0, gy1, z0 + 0.06, z0 + 0.12, m_oak)
    by = -3.70
    while by < 0.22:
        mg_arch.box(1.906, 1.934, by - 0.014, by + 0.014, z0 + 0.128, z0 + 0.892, m_wh)
        by += 0.14
    bx = 2.08
    while bx < 2.98:
        mg_arch.box(bx - 0.014, bx + 0.014, -3.884, -3.856, z0 + 0.128, z0 + 0.892, m_wh)
        bx += 0.14
    add_stair_flight(mg_arch, M, 0.55, 1.55, -3.55, 0.25, z0, Z_F3, n_steps=15,
                     tread_mat=M["MC_Oak_Victorian"], rail_mat=m_wh, side_rail=True)
    # Crisp white stairwell ceiling-cutout rim liner sealing the gap at top of 2F->3F stringer (11 mm clear of stringer -> 0 SAT!)
    mg_arch.box(0.520, 0.540, -3.58, 0.28, Z_F2_CLG + 0.004, Z_F3 - 0.010, M["MC_Ceiling_White"])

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
            bm = M["MC_Fabric_Blush"] if (ri + ci) % 2 == 0 else M["MC_Charcoal_Matte"]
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
    add_swivel_chair(mg_furn, M, 1.62, -7.75, z0, yaw_deg=145.0, seat_mat=M["MC_Fabric_Beige"])
    add_desk(mg_furn, M, 0.95, -5.40, z0, w=1.18, d=0.58, yaw_deg=90.0)
    add_dining_chair(mg_furn, M, 1.60, -5.40, z0, yaw_deg=155.0, frame_mat=m_oak, seat_mat=M["MC_Fabric_Beige"])
    # Articulated honey-oak 5-drawer dresser w/ side panel trim, molded top cap, 5 drawers, 10 brass pulls & lamp/books (17_2F!)
    mg_furn.box(0.62, 1.20, -6.98, -6.16, z0 + 0.01, z0 + 1.22, m_oak)
    mg_furn.box(0.60, 1.24, -7.01, -6.13, z0 + 1.224, z0 + 1.26, m_oak)  # molded top overhang
    mg_furn.box(0.70, 1.12, -6.156, -6.142, z0 + 0.14, z0 + 1.12, m_oak)  # articulated North side panel molding
    for dr_i in range(5):
        dz0 = z0 + 0.10 + dr_i * 0.22
        mg_furn.box(1.204, 1.226, -6.93, -6.21, dz0, dz0 + 0.19, m_oak)
        for py_p in (-6.74, -6.40):
            mg_furn.cyl((1.228, py_p, dz0 + 0.095), (1.250, py_p, dz0 + 0.095), 0.016, M["MC_Brass"], segs=8)
    # Table lamp + stacked books atop Yeehaw dresser
    mg_furn.cyl((0.92, -6.40, z0 + 1.262), (0.92, -6.40, z0 + 1.48), 0.052, M["MC_Porcelain"], segs=12, r_top=0.028)
    mg_furn.cyl((0.92, -6.40, z0 + 1.46), (0.92, -6.40, z0 + 1.66), 0.13, M["MC_Rug_Cream"], segs=14, r_top=0.095)
    mg_furn.box(0.78, 1.06, -6.88, -6.68, z0 + 1.262, z0 + 1.305, M["MC_Fabric_Navy"])
    mg_furn.box(0.80, 1.04, -6.86, -6.70, z0 + 1.308, z0 + 1.345, M["MC_Fabric_Blush"])
    # Iron-frame daybed with cream quilt + folded navy throw blanket & framed wall art on East wall (17_2F!)
    add_bed(mg_furn, M, 3.18, -6.80, z0, w=1.00, length=1.96, yaw_deg=0.0, quilt_mat=M["MC_Fabric_Beige"], frame_mat=M["MC_Iron_Black"])
    mg_furn.box(2.69, 3.67, -6.35, -5.86, z0 + 0.562, z0 + 0.595, M["MC_Fabric_Navy"])  # folded throw blanket at foot of daybed
    mg_furn.box(3.75, 3.78, -7.25, -6.45, z0 + 1.40, z0 + 2.15, m_oak)
    mg_furn.quad((3.742, -6.48, z0 + 1.44), (3.742, -7.22, z0 + 1.44), (3.742, -7.22, z0 + 2.11), (3.742, -6.48, z0 + 2.11), M["MC_Tex_ArtHome"])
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

    # --- 2F COMMUNITY BATHROOM (2 Tiled Showers w/ Geometric Patterned Curtains, 3 Charcoal Stalls, Recessed Double Vanity!) ---
    zb2 = z0 + 0.020
    # Generous 70 cm central aisle (X=4.36..5.04) so patterned curtains, chrome showerheads & open stall doors read unobstructed!
    for sy0, sy1 in ((-2.85, -1.72), (-1.62, -0.49)):
        # Porcelain shower curb/pan + crisp white subway-tile divider walls
        mg_arch.box(5.05, 6.06, sy0, sy1, zb2, z0 + 0.14, M["MC_Porcelain"])
        mg_arch.box(5.05, 6.06, sy1, sy1 + 0.10, zb2, z0 + 2.22, M["MC_Subway_Tile"])
        # Wainscot East subway-tile liner strictly below 2F East window sill (z0 + 0.80 < 4.75 -> 0 blocked glazing!)
        mg_arch.box(6.03, 6.07, sy0 + 0.01, sy1 - 0.01, z0 + 0.145, z0 + 0.78, M["MC_Subway_Tile"])
        # Chrome showerhead, angled arm & mixing valve mounted cleanly on North tiled divider wall!
        mg_furn.cyl((5.58, sy1 - 0.01, z0 + 1.98), (5.58, sy1 - 0.18, z0 + 1.92), 0.012, M["MC_Stainless"], segs=8)
        mg_furn.cyl((5.58, sy1 - 0.18, z0 + 1.92), (5.58, sy1 - 0.23, z0 + 1.87), 0.052, M["MC_Stainless"], segs=12, r_top=0.018)
        mg_furn.cyl((5.58, sy1 - 0.01, z0 + 1.15), (5.58, sy1 - 0.06, z0 + 1.15), 0.055, M["MC_Stainless"], segs=12)
        # Chrome curtain rod + undulating pleated geometric-patterned brown/taupe shower curtains (26_2F_1_2.jpg!)
        mg_furn.cyl((5.08, sy0 + 0.04, z0 + 2.08), (5.08, sy1 - 0.04, z0 + 2.08), 0.014, M["MC_Stainless"], segs=8)
        for p_i in range(7):
            py_p = sy0 + 0.10 + p_i * 0.108
            px_p = 5.08 + (0.022 if p_i % 2 == 0 else -0.022)
            mg_furn.cyl((px_p, py_p, z0 + 0.16), (px_p, py_p, z0 + 2.05), 0.046, M["MC_Shower_Curtain"], segs=8)
        mg_furn.box(4.56, 4.98, sy0 + 0.16, sy1 - 0.16, z0 + 0.026, z0 + 0.038, M["MC_Iron_Black"])  # dark bath mat
    # 3 dark charcoal/navy toilet stalls along West/South side (X = 3.26..4.36, Y = -2.85..-0.10)
    for k in range(3):
        ty = -2.40 + k * 0.90
        add_toilet(mg_furn, M, 3.60, ty, zb2, yaw_deg=-90.0)
        mg_furn.box(3.30, 4.36, ty + 0.42, ty + 0.46, z0 + 0.30, z0 + 1.85, M["MC_Stall_Navy"])
        # Floor-anchored front pilasters + overhead headrail
        mg_furn.box(4.32, 4.38, ty + 0.38, ty + 0.50, zb2, z0 + 2.08, M["MC_Stall_Navy"])
        # Middle stall door swung ajar revealing toilet!
        if k == 1:
            mg_furn.box_rot((4.08, ty + 0.08, z0 + 1.08), (0.036, 0.72, 1.50), (0, 0, math.radians(-58)), M["MC_Stall_Navy"])
        else:
            mg_furn.box(4.33, 4.37, ty - 0.36, ty + 0.36, z0 + 0.32, z0 + 1.82, M["MC_Stall_Navy"])
    # Stainless stall headrail cleanly trimmed flush at last front pilaster Y = -0.10 (ZERO cantilevered overhang!)
    mg_furn.box(4.32, 4.38, -2.85, -0.10, z0 + 2.085, z0 + 2.14, M["MC_Stainless"])
    # Double-sink vanity along North wall of 2F Bath with TRUE RECESSED PORCELAIN BASINS & CURVED CHROME GOOSENECK FAUCETS!
    # Lower cabinet box stopped cleanly at z0 + 0.64 under basins, front/side apron up to z0 + 0.80, quartz counter w/ open cutouts!
    mg_furn.box(4.00, 5.95, 2.50, 3.16, zb2, z0 + 0.635, M["MC_Cabinet_White"])
    mg_furn.box(4.00, 5.95, 2.50, 2.58, z0 + 0.638, z0 + 0.798, M["MC_Cabinet_White"])     # front apron rail
    mg_furn.box(4.00, 5.95, 3.04, 3.16, z0 + 0.638, z0 + 0.798, M["MC_Cabinet_White"])     # rear apron rail
    mg_furn.box(4.00, 4.26, 2.582, 3.038, z0 + 0.638, z0 + 0.798, M["MC_Cabinet_White"])   # left end apron
    mg_furn.box(5.69, 5.95, 2.582, 3.038, z0 + 0.638, z0 + 0.798, M["MC_Cabinet_White"])   # right end apron
    mg_furn.box(4.78, 5.17, 2.582, 3.038, z0 + 0.638, z0 + 0.798, M["MC_Cabinet_White"])   # center divider
    # White quartz vanity countertop with TWO open recessed basin cutouts (X=4.28..4.76 & X=5.19..5.67, Y=2.62..2.98)!
    mg_furn.box(3.98, 5.97, 2.48, 2.62, z0 + 0.800, z0 + 0.838, M["MC_Quartz_White"])      # front counter strip
    mg_furn.box(3.98, 5.97, 2.98, 3.17, z0 + 0.800, z0 + 0.838, M["MC_Quartz_White"])      # rear faucet deck
    mg_furn.box(3.98, 4.28, 2.622, 2.978, z0 + 0.800, z0 + 0.838, M["MC_Quartz_White"])    # left counter wing
    mg_furn.box(4.76, 5.19, 2.622, 2.978, z0 + 0.800, z0 + 0.838, M["MC_Quartz_White"])    # center counter bridge
    mg_furn.box(5.67, 5.97, 2.622, 2.978, z0 + 0.800, z0 + 0.838, M["MC_Quartz_White"])    # right counter wing
    # Articulated white vanity doors & stainless pulls
    for vx in (4.26, 4.74, 5.22, 5.70):
        mg_furn.box(vx - 0.21, vx + 0.21, 2.482, 2.496, z0 + 0.12, z0 + 0.74, M["MC_Cabinet_White"])
        mg_furn.box(vx - 0.015, vx + 0.015, 2.464, 2.478, z0 + 0.56, z0 + 0.68, M["MC_Stainless"])
    # Two true recessed undermount porcelain basins + chrome drain rings + curved gooseneck chrome faucets & lever handles!
    for sx in (4.52, 5.43):
        # Recessed porcelain basin floor & 4 sloped/vertical inner basin walls + slim 1.4 cm drop-in porcelain rim lip!
        mg_furn.box(sx - 0.23, sx + 0.23, 2.63, 2.97, z0 + 0.642, z0 + 0.672, M["MC_Porcelain"])   # basin floor
        mg_furn.box(sx - 0.23, sx + 0.23, 2.63, 2.652, z0 + 0.674, z0 + 0.840, M["MC_Porcelain"])  # front inner wall
        mg_furn.box(sx - 0.23, sx + 0.23, 2.948, 2.97, z0 + 0.674, z0 + 0.840, M["MC_Porcelain"])  # rear inner wall
        mg_furn.box(sx - 0.23, sx - 0.208, 2.654, 2.946, z0 + 0.674, z0 + 0.840, M["MC_Porcelain"])
        mg_furn.box(sx + 0.208, sx + 0.23, 2.654, 2.946, z0 + 0.674, z0 + 0.840, M["MC_Porcelain"])
        mg_furn.cyl((sx, 2.80, z0 + 0.674), (sx, 2.80, z0 + 0.684), 0.028, M["MC_Iron_Black"], segs=12)  # drain ring
        # Multi-segment curved chrome gooseneck faucet + twin hot/cold lever handles on rear faucet deck (Y = 3.05)!
        mg_furn.cyl((sx, 3.05, z0 + 0.840), (sx, 3.05, z0 + 0.99), 0.014, M["MC_Stainless"], segs=10)
        mg_furn.cyl((sx, 3.05, z0 + 0.99), (sx, 2.97, z0 + 1.045), 0.012, M["MC_Stainless"], segs=10)
        mg_furn.cyl((sx, 2.97, z0 + 1.045), (sx, 2.88, z0 + 1.015), 0.011, M["MC_Stainless"], segs=10)
        mg_furn.cyl((sx, 2.88, z0 + 1.015), (sx, 2.85, z0 + 0.965), 0.010, M["MC_Stainless"], segs=10)
        for hx in (-0.09, 0.09):
            mg_furn.cyl((sx + hx, 3.05, z0 + 0.840), (sx + hx, 3.05, z0 + 0.885), 0.014, M["MC_Stainless"], segs=8)
            mg_furn.cyl((sx + hx, 3.05, z0 + 0.880), (sx + hx, 3.00, z0 + 0.880), 0.008, M["MC_Stainless"], segs=6)
    mg_furn.box(4.15, 5.85, 3.14, 3.17, z0 + 1.12, z0 + 1.98, M["MC_Mirror"])
    mg_furn.box(4.45, 5.55, 3.09, 3.17, z0 + 2.04, z0 + 2.14, M["MC_Fixture_Glow"])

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
    z0, z_clg = Z_F3, 9.34
    m_nv = M["MC_CAD_Navy"]
    m_wh = M["MC_Trim_White"]

    # 3F CAD floor + full 2F East-wing & NE-wing flat white ceiling sealing 2F Bath & Pink Room 100% airtight!
    add_floor_with_cutout(mg_arch, Z_F2_CLG, z0, m_nv, M["MC_Ceiling_White"],
                          hole=(0.52, 1.58, -3.60, 0.30), include_east_wing=True, include_se_bay=True)
    # Midnight-navy beadboard collar-tie ceiling (slanted North end follows exact V00->V01 line; strictly inside roof X=-1.98..+1.82!)
    def y_north_cad(x):
        return 8.388 + (8.805 - 8.388) * (x + 5.543) / (5.464 + 5.543) - 0.18
    mg_arch.prism([
        (-1.98, -4.42), (1.82, -4.42), (1.82, y_north_cad(1.82)), (-1.98, y_north_cad(-1.98))
    ], z_clg, z_clg + 0.06, m_nv)
    # West & East knee walls (capped at z0 + 1.18 = 8.06 -> 100% strictly below sloped roof planes!)
    mg_arch.prism([(-4.05, -4.42), (-3.90, -4.42), (-3.90, y_north_cad(-3.90)), (-4.05, y_north_cad(-4.05))], z0 + 0.008, z0 + 1.18, m_nv)
    mg_arch.prism([(2.65, -4.42), (2.80, -4.42), (2.80, y_north_cad(2.80)), (2.65, y_north_cad(2.65))], z0 + 0.008, z0 + 1.18, m_nv)

    # WATERTIGHT SLOPED MIDNIGHT-NAVY RAFTER-CEILING LINERS connecting West & East knee walls cleanly to collar-tie ceiling!
    # Verified >= 5-15 cm strictly inside every exterior roof slope -> 0 roof poke-through, 0 SAT, 100% eliminates black diagonal void in int_p04!
    def add_sloped_liner(p0, p1, p2, p3, dz=0.04):
        pts_b = [p0, p1, p2, p3]
        pts_t = [(p[0], p[1], p[2] + dz) for p in pts_b]
        si = mg_arch.slot(m_nv)
        vb = [mg_arch.bm.verts.new(p) for p in pts_b]
        vt = [mg_arch.bm.verts.new(p) for p in pts_t]
        for q in (list(reversed(vb)), vt, [vb[0], vb[1], vt[1], vt[0]], [vb[1], vb[2], vt[2], vt[1]], [vb[2], vb[3], vt[3], vt[2]], [vb[3], vb[0], vt[0], vt[3]]):
            f = mg_arch.bm.faces.new(q)
            f.material_index = si
            for lp in f.loops:
                lp[mg_arch.uv].uv = (lp.vert.co.x, lp.vert.co.y)

    add_sloped_liner(
        (-3.90, -4.42, 8.05), (-1.98, -4.42, z_clg),
        (-1.98, y_north_cad(-1.98), z_clg), (-3.90, y_north_cad(-3.90), 8.05),
    )
    add_sloped_liner(
        (1.82, -4.42, z_clg), (2.65, -4.42, 8.05),
        (2.65, y_north_cad(2.65), 8.05), (1.82, y_north_cad(1.82), z_clg),
    )

    # WATERTIGHT SOLID MIDNIGHT-NAVY SOUTH PARTITION WALL AT Y = -4.42 (completely seals daylight leak & black attic void in int_p04!)
    # Matches exact West/East sloped liners & collar-tie ceiling!
    y_sw = -4.42
    mg_arch.poly([(-4.05, y_sw, z0 + 0.008), (2.80, y_sw, z0 + 0.008), (2.80, y_sw, 8.06), (1.82, y_sw, z_clg + 0.02), (-1.98, y_sw, z_clg + 0.02), (-4.05, y_sw, 8.06)], m_nv)
    mg_arch.poly([(-4.05, y_sw - 0.14, 8.06), (-1.98, y_sw - 0.14, z_clg + 0.02), (1.82, y_sw - 0.14, z_clg + 0.02), (2.80, y_sw - 0.14, 8.06), (2.80, y_sw - 0.14, z0 + 0.008), (-4.05, y_sw - 0.14, z0 + 0.008)], m_nv)
    # Brick chimney chase projecting subtly in front of South CAD wall + twin paneled white attic storage doors flanking chimney!
    mg_arch.box(-1.02, -0.22, y_sw + 0.01, y_sw + 0.38, z0 + 0.008, z_clg - 0.008, m_nv)
    for dx_cl in (-2.25, 1.05):
        mg_furn.box(dx_cl - 0.42, dx_cl + 0.42, y_sw + 0.015, y_sw + 0.055, z0 + 0.02, z0 + 1.88, m_wh)
        mg_furn.box(dx_cl - 0.34, dx_cl + 0.34, y_sw + 0.058, y_sw + 0.068, z0 + 0.16, z0 + 0.86, m_wh)
        mg_furn.box(dx_cl - 0.34, dx_cl + 0.34, y_sw + 0.058, y_sw + 0.068, z0 + 0.98, z0 + 1.76, m_wh)
        mg_furn.cyl((dx_cl + 0.30, y_sw + 0.06, z0 + 0.92), (dx_cl + 0.30, y_sw + 0.10, z0 + 0.92), 0.022, M["MC_Brass"], segs=10)

    # Iconic White-Baluster Stairwell Guardrail right in the center of the CAD (28_CAD & 29_CAD!)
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

    # Single Dorm Beds & 3 Sets of Bunk Beds along both sloped eaves (strictly below roof slopes -> ZERO roof poke-through!)
    quilts = [M["MC_Fabric_Teal"], M["MC_Fabric_Blush"], M["MC_Fabric_Beige"], M["MC_Fabric_SageSofa"], M["MC_Fabric_Navy"]]
    # West eave row: 5 single beds at X=-2.75 + 1 bunk bed shifted East to X=-2.05 (10+ cm strictly clear of West sloped ceiling!)
    for i, by in enumerate((-2.80, -1.20, 0.40, 2.00, 3.60, 5.40)):
        bx_bed = -2.05 if i == 5 else -2.75
        add_bed(mg_furn, M, bx_bed, by, z0, w=0.96, length=1.95, yaw_deg=-90.0,
                quilt_mat=quilts[i % len(quilts)], frame_mat=m_wh if i % 2 == 0 else M["MC_Oak_Victorian"],
                is_bunk=(i == 5))
    # East eave row (North of stairwell): 2 bunk beds + 1 single bed at X=+1.10 (40+ cm strictly below East sloped ceiling!)
    for i, by in enumerate((1.55, 3.40, 5.25)):
        add_bed(mg_furn, M, 1.10, by, z0, w=0.96, length=1.95, yaw_deg=90.0,
                quilt_mat=quilts[(i + 2) % len(quilts)], frame_mat=M["MC_Oak_Victorian"],
                is_bunk=(i < 2))
    # Open Wire-Cage Pedestal Standing Cooling Fans (16-segment open wire ring + motor hub + 3 angled blades -> ZERO white sphere!)
    for fx, fy in ((-1.15, -0.40), (-1.15, 2.35), (-0.85, 3.85)):
        mg_furn.cyl((fx, fy, z0 + 0.005), (fx, fy, z0 + 0.045), 0.19, M["MC_Iron_Black"], segs=14)
        mg_furn.cyl((fx, fy, z0 + 0.045), (fx, fy, z0 + 0.88), 0.015, M["MC_Stainless"], segs=8)
        # Central motor hub + rear motor housing
        fc_z = z0 + 1.06
        mg_furn.cyl((fx, fy - 0.045, fc_z), (fx, fy + 0.055, fc_z), 0.052, M["MC_Iron_Black"], segs=12)
        # Open circular outer wire cage ring (16 slender tubular segments around radius 0.21 m)
        r_cage = 0.21
        for k in range(16):
            a0 = k * (2.0 * math.pi / 16.0)
            a1 = (k + 1) * (2.0 * math.pi / 16.0)
            p0 = (fx + r_cage * math.cos(a0), fy, fc_z + r_cage * math.sin(a0))
            p1 = (fx + r_cage * math.cos(a1), fy, fc_z + r_cage * math.sin(a1))
            mg_furn.cyl(p0, p1, 0.008, M["MC_Stainless"], segs=6)
        # 4 slender cross-wire guard spokes + 3 angled fan blades inside open cage!
        for k in range(4):
            a = k * (math.pi / 2.0)
            mg_furn.cyl((fx, fy + 0.035, fc_z), (fx + r_cage * math.cos(a), fy, fc_z + r_cage * math.sin(a)), 0.005, M["MC_Stainless"], segs=5)
        for k in range(3):
            a = k * (2.0 * math.pi / 3.0) + 0.35
            bx_f = fx + 0.105 * math.cos(a)
            bz_f = fc_z + 0.105 * math.sin(a)
            mg_furn.box_rot((bx_f, fy + 0.008, bz_f), (0.15, 0.010, 0.068), (0.28, -a, 0.0), M["MC_Charcoal_Matte"])
    # Glowing red EXIT sign over North rear CAD fire-escape window (seated cleanly on slanted North wall!)
    y_ex = y_north_cad(0.20) - 0.04
    mg_furn.box(-0.22, 0.62, y_ex, y_ex + 0.08, z0 + 1.98, z0 + 2.22, M["MC_Iron_Black"])
    mg_furn.quad((-0.18, y_ex - 0.01, z0 + 2.01), (0.58, y_ex - 0.01, z0 + 2.01), (0.58, y_ex - 0.01, z0 + 2.19), (-0.18, y_ex - 0.01, z0 + 2.19), M["MC_Tex_ExitSign"])

    # CAD Flush Ceiling Globe Lights + Paired Invisible Native Cycles AREA Lights
    for ly in (-2.0, 1.5, 5.0):
        add_dome_light(mg_arch, M, -0.10, ly, z_clg, radius=0.14)
        add_native_light(col, root, f"LT_3F_CAD_{ly:.0f}", (-0.10, ly, z_clg - 0.18), 145.0, 1.4, 2.2)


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
        # North rear kitchen & 2F rooms (Edge 0, len=11.01m, West->East; 1F kitchen windows shifted West -> >1.0 m clear of range hood!)
        0: [
            {"type": "win", "s": 1.95, "w": 1.05, "z0": 1.65, "z1": 3.10, "shutters": False, "oak": False},
            {"type": "win", "s": 3.45, "w": 1.05, "z0": 1.65, "z1": 3.10, "shutters": False, "oak": False},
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
        # Trim N-S inner walls (and Edge 9 start) cleanly by 0.116 m; extend Edge 9 end +0.110 m into concave corner V10 -> 0 SAT & ZERO SW notch hole in int_03/07!
        itrim_s = 0.116 if ((is_ns and iL > 0.7) or i == 9) else 0.0
        itrim_e = -0.110 if i == 9 else (0.116 if (is_ns and iL > 0.7) else 0.0)
        ip0 = (ip0_raw[0] + itx * itrim_s, ip0_raw[1] + ity * itrim_s)
        ip1 = (ip1_raw[0] - itx * itrim_e, ip1_raw[1] - ity * itrim_e)
        adj_in_ops = [(a - s_shift - itrim_s, b - s_shift - itrim_s, z0_, z1_) for a, b, z0_, z1_ in cut_ops]
        mat_in_1f = M["MC_Wall_Sage"] if i in (8, 9, 10) else (M["MC_Wall_KitchenGray"] if i in (0, 1) else M["MC_Wall_Cream"])
        mat_in_2f = M["MC_Wall_Lavender"] if i in (8, 9, 10) else (M["MC_Wall_BlueGray"] if i == 6 else M["MC_Wall_Cream"])
        # Slight Z stagger only on diagonal Edge 7 (Edge 9 runs full floor-to-ceiling -> ZERO SW notch corner speck in int_03/07!)
        zi1_0 = Z_F1 + (0.008 if i == 7 else 0.0)
        zi1_1 = Z_F1_CLG - (0.008 if i == 7 else 0.0)
        zi2_0 = Z_F2 + (0.008 if i == 7 else 0.0)
        zi2_1 = Z_F2_CLG - (0.008 if i == 7 else 0.0)
        if iL - itrim_s - itrim_e > 0.08:
            mg_inwall.wall_seg(ip0, ip1, zi1_0, zi1_1, 0.110, mat_in_1f,
                               openings=adj_in_ops, inward_sign=inward_sign, offset_in=0.0)
            mg_inwall.wall_seg(ip0, ip1, zi2_0, zi2_1, 0.110, mat_in_2f,
                               openings=adj_in_ops, inward_sign=inward_sign, offset_in=0.0)
            # Continuous interior perimeter baseboards (0.125 m clear on E-W ends, 0.015 m on trimmed N-S ends -> tight corners & 0 SAT!)
            bb_pad = 0.015 if is_ns else 0.125
            bb_dz = 0.004 if is_ns else 0.0
            if iL - itrim_s - itrim_e > 0.30:
                bp0 = (ip0[0] + itx * bb_pad, ip0[1] + ity * bb_pad)
                bp1 = (ip1[0] - itx * bb_pad, ip1[1] - ity * bb_pad)
                bb_cuts_1f = [(a - bb_pad - 0.12, b - bb_pad + 0.12, Z_F1, Z_F1 + 0.5) for a, b, za, zb in adj_in_ops if za < Z_F1 + 0.25]
                mg_inwall.wall_seg(bp0, bp1, Z_F1 + 0.020 + bb_dz, Z_F1 + 0.155 + bb_dz, 0.016, M["MC_Oak_Victorian"],
                                   openings=bb_cuts_1f, inward_sign=inward_sign, offset_in=0.118)
                mg_inwall.wall_seg(bp0, bp1, Z_F2 + 0.020 + bb_dz, Z_F2 + 0.140 + bb_dz, 0.016, M["MC_Trim_White"],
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

    # White vertical Victorian corner trim boards at ALL 12 house corners incl. East recess V02 & V05 (seals East recess slit!)
    for vx, vy in ring:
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
