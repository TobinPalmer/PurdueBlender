"""Core coordinate transform, MeshGroup, materials, and reusable primitives for Marwood Cooperative."""
import math
import random
from pathlib import Path
import bpy
import bmesh
from mathutils import Vector

# Exact Purdue GIS FID 827 local-campus house frame anchored to V10:
# V10 = (783.385655, -456.040378)
# +v runs SSW -> NNE along the WNW parking-lot front facade (V10 -> V11, 29.550 m)
# +u runs WNW -> ESE inward into the house (perpendicular right of +v)
OX, OY = 783.3856546273782, -456.04037803883174
VX, VY = 0.4089607089262273, 0.9125520032056022
UX, UY = 0.9125520032056022, -0.4089607089262273

# Exact 12 GIS vertices in (u, v) meters:
GIS_UV = [
    (13.112, 30.143),  # V00 NNE corner
    (13.535, 20.653),  # V01 East flat-roof/NE wing seam
    (15.100, 20.836),  # V02 NE rear wing north outer corner
    (14.754, 14.916),  # V03 NE rear wing south outer corner
    (11.329, 14.522),  # V04 Center rear recessed north corner
    (11.377,  7.027),  # V05 Center rear recessed south corner
    (14.364,  7.020),  # V06 SE rear wing north outer corner
    (14.389,  1.883),  # V07 SE rear wing south outer corner
    ( 9.293,  1.774),  # V08 South step-in
    ( 9.037,  0.733),  # V09 South bend
    ( 0.000,  0.000),  # V10 SSW front corner
    ( 0.000, 29.550),  # V11 NNW front corner
]

TEX_DIR = Path(__file__).resolve().parent.parent / "textures"


def to_world(u, v, z):
    return (OX + u * UX + v * VX, OY + u * UY + v * VY, z)


class MeshGroup:
    """Multi-material mesh accumulator emitting exact right-handed outward normals (NEVER calls recalc_face_normals)."""

    def __init__(self, name, mats):
        self.name = name
        self.mats = mats
        self.bm = bmesh.new()
        self.uv_layer = self.bm.loops.layers.uv.new("UVMap")
        self.mat_slots = []
        self.mat_map = {}

    def _slot(self, mat_name):
        if mat_name not in self.mat_map:
            self.mat_map[mat_name] = len(self.mat_slots)
            self.mat_slots.append(self.mats[mat_name])
        return self.mat_map[mat_name]

    def add_quad_w(self, p0, p1, p2, p3, mat_name, uvs=None):
        """Add a single CCW quad given world-space points."""
        if mat_name is None:
            return
        slot = self._slot(mat_name)
        verts = [self.bm.verts.new(p) for p in (p0, p1, p2, p3)]
        try:
            f = self.bm.faces.new(verts)
        except ValueError:
            return
        f.material_index = slot
        uv_coords = uvs if uvs else [(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)]
        for loop, uv in zip(f.loops, uv_coords):
            loop[self.uv_layer].uv = uv

    def add_tri_w(self, p0, p1, p2, mat_name, uvs=None):
        if mat_name is None:
            return
        slot = self._slot(mat_name)
        verts = [self.bm.verts.new(p) for p in (p0, p1, p2)]
        try:
            f = self.bm.faces.new(verts)
        except ValueError:
            return
        f.material_index = slot
        uv_coords = uvs if uvs else [(0.0, 0.0), (1.0, 0.0), (0.5, 1.0)]
        for loop, uv in zip(f.loops, uv_coords):
            loop[self.uv_layer].uv = uv

    def add_quad(self, p0, p1, p2, p3, mat_name, uvs=None):
        """Add a single CCW quad given house-local (u, v, z) tuples."""
        self.add_quad_w(to_world(*p0), to_world(*p1), to_world(*p2), to_world(*p3), mat_name, uvs)

    def add_tri(self, p0, p1, p2, mat_name, uvs=None):
        self.add_tri_w(to_world(*p0), to_world(*p1), to_world(*p2), mat_name, uvs)

    def add_box(self, u0, u1, v0, v1, z0, z1, mat_name, face_mats=None):
        """Add an axis-aligned box in house (u, v, z) with exact outward CCW faces.
        face_mats dict keys: 0=-u, 1=+u, 2=-v, 3=+v, 4=-z, 5=+z. Set value to None to cull shared internal faces!
        """
        if u1 <= u0 + 1e-6 or v1 <= v0 + 1e-6 or z1 <= z0 + 1e-6:
            return
        fm = face_mats or {}
        # Since (u, v, z) is right-handed (u x v = +z? Wait: UX*VY - UY*VX = UX^2 + UY^2 = +1! YES! Right-handed!)
        # Wait: let's double check u x v:
        # UX = 0.91255, UY = -0.40896; VX = 0.40896, VY = 0.91255
        # UX*VY - UY*VX = 0.91255^2 + 0.40896^2 = +1.0! So (u, v, z) is EXACTLY right-handed!
        p = [
            to_world(u0, v0, z0), to_world(u1, v0, z0), to_world(u1, v1, z0), to_world(u0, v1, z0),
            to_world(u0, v0, z1), to_world(u1, v0, z1), to_world(u1, v1, z1), to_world(u0, v1, z1),
        ]
        # Outward CCW vertex ordering for each face of a right-handed (u, v, z) box:
        faces = [
            (0, (p[3], p[0], p[4], p[7])),  # -u (front WNW face; looking at -u from outside: left=+v(3), right=-v(0)!)
            (1, (p[1], p[2], p[6], p[5])),  # +u (rear ESE face; looking at +u from outside: left=-v(1), right=+v(2)!)
            (2, (p[0], p[1], p[5], p[4])),  # -v (south SSW face)
            (3, (p[2], p[3], p[7], p[6])),  # +v (north NNE face)
            (4, (p[0], p[3], p[2], p[1])),  # -z (bottom)
            (5, (p[4], p[5], p[6], p[7])),  # +z (top)
        ]
        for idx, quad in faces:
            m = fm[idx] if idx in fm else mat_name
            if m is not None:
                self.add_quad_w(*quad, m)

    def add_prism_uv(self, poly_uv, z0, z1, mat_name, top_mat=None, bot_mat=None, cap_top=True, cap_bot=True):
        """Extrude a CCW 2D polygon in (u, v) from z0 to z1 with exact outward side & cap normals."""
        n = len(poly_uv)
        # Ensure CCW orientation in (u, v)
        area2 = sum(poly_uv[i][0] * poly_uv[(i + 1) % n][1] - poly_uv[(i + 1) % n][0] * poly_uv[i][1] for i in range(n))
        pts = list(poly_uv) if area2 > 0 else list(reversed(poly_uv))
        for i in range(n):
            u0, v0 = pts[i]
            u1, v1 = pts[(i + 1) % n]
            self.add_quad((u0, v0, z0), (u1, v1, z0), (u1, v1, z1), (u0, v0, z1), mat_name)
        if cap_top:
            slot = self._slot(top_mat or mat_name)
            vs = [self.bm.verts.new(to_world(u, v, z1)) for u, v in pts]
            try:
                f = self.bm.faces.new(vs)
                f.material_index = slot
            except ValueError:
                pass
        if cap_bot:
            slot = self._slot(bot_mat or mat_name)
            vs = [self.bm.verts.new(to_world(u, v, z0)) for u, v in reversed(pts)]
            try:
                f = self.bm.faces.new(vs)
                f.material_index = slot
            except ValueError:
                pass

    def add_cyl(self, uc, vc, r, z0, z1, mat_name, segs=12, r_top=None, cap_bot=True, cap_top=True):
        rt = r if r_top is None else r_top
        ring_b = [(uc + r * math.cos(2 * math.pi * i / segs), vc + r * math.sin(2 * math.pi * i / segs), z0) for i in range(segs)]
        ring_t = [(uc + rt * math.cos(2 * math.pi * i / segs), vc + rt * math.sin(2 * math.pi * i / segs), z1) for i in range(segs)]
        for i in range(segs):
            j = (i + 1) % segs
            self.add_quad(ring_b[i], ring_b[j], ring_t[j], ring_t[i], mat_name)
        if cap_top and rt > 1e-5:
            slot = self._slot(mat_name)
            vs = [self.bm.verts.new(to_world(*p)) for p in ring_t]
            try:
                f = self.bm.faces.new(vs)
                f.material_index = slot
            except ValueError:
                pass
        if cap_bot and r > 1e-5:
            slot = self._slot(mat_name)
            vs = [self.bm.verts.new(to_world(*p)) for p in reversed(ring_b)]
            try:
                f = self.bm.faces.new(vs)
                f.material_index = slot
            except ValueError:
                pass

    def add_lathe(self, uc, vc, profile, mat_name, segs=12):
        """Add a turned solid of revolution from list of (z, radius) pairs."""
        for k in range(len(profile) - 1):
            z0, r0 = profile[k]
            z1, r1 = profile[k + 1]
            self.add_cyl(uc, vc, max(r0, 1e-4), z0, z1, mat_name, segs=segs, r_top=max(r1, 1e-4),
                         cap_bot=(k == 0), cap_top=(k == len(profile) - 2))

    def add_organic_shrub(self, uc, vc, z0, rx, ry, h, mat_main="MRW_Foliage", mat_dark="MRW_FoliageDark", seed=1):
        """Dense, lush, multi-tiered dark-evergreen botanical foundation shrub (rich inner sprigs + ~180 angled leaves — zero sparse twigs or faceted blobs!)."""
        rng = random.Random(seed)
        # 5 short inner woody root stems tucked deep inside the dense evergreen foliage
        for s in range(5):
            ang = 2.0 * math.pi * s / 5.0 + rng.uniform(-0.2, 0.2)
            self.add_cyl(uc + 0.03 * math.cos(ang), vc + 0.03 * math.sin(ang), 0.015, z0, z0 + h * 0.42,
                         "MRW_Bark", segs=5, r_top=0.008)
        # 180 dense overlapping botanical leaf-fronds distributed across 3 concentric canopy shells (inner shadow core + mid + outer tips!)
        n_leaves = 180
        for i in range(n_leaves):
            t = (i + 0.5) / n_leaves
            phi = math.acos(1.0 - 0.96 * t)  # full dome right down to mulch base!
            theta = i * 2.399963 + rng.uniform(-0.15, 0.15)
            # 3 radial density layers so shrub reads rich, deep and non-transparent from every angle
            layer = i % 3
            r_shell = rng.uniform(0.32, 0.58) if layer == 0 else (rng.uniform(0.58, 0.84) if layer == 1 else rng.uniform(0.80, 1.04))
            lu = uc + rx * r_shell * math.sin(phi) * math.cos(theta)
            lv = vc + ry * r_shell * math.sin(phi) * math.sin(theta)
            lz = z0 + h * (0.04 + 0.94 * math.cos(phi)) * rng.uniform(0.86, 1.04)
            lz = max(z0 + 0.03, lz)
            ll = min(rx, ry) * rng.uniform(0.28, 0.44)
            lw = ll * rng.uniform(0.56, 0.76)
            dx, dy = math.cos(theta), math.sin(theta)
            px, py = -dy, dx
            tilt_z = rng.uniform(-0.02, 0.07) * (1.0 - 0.5 * t)
            p_base = (lu - dx * ll * 0.35, lv - dy * ll * 0.35, lz - tilt_z * 0.4)
            p_tip = (lu + dx * ll * 0.65, lv + dy * ll * 0.65, lz + tilt_z)
            p_l = (lu + dx * ll * 0.12 + px * lw * 0.5, lv + dy * ll * 0.12 + py * lw * 0.5, lz + tilt_z * 0.5 + 0.015)
            p_r = (lu + dx * ll * 0.12 - px * lw * 0.5, lv + dy * ll * 0.12 - py * lw * 0.5, lz + tilt_z * 0.5 - 0.010)
            mat = mat_dark if (layer == 0 or i % 4 == 0) else mat_main
            self.add_quad(p_base, p_r, p_tip, p_l, mat)

    def add_indoor_plant(self, uc, vc, z0, h=0.85, seed=7):
        """Potted multi-stem branching indoor ficus/rubber plant (realistic stems + soft angled oval leaves!)."""
        rng = random.Random(seed)
        # Ceramic pot + soil
        self.add_lathe(uc, vc, [(z0, 0.11), (z0 + 0.24, 0.15), (z0 + 0.26, 0.16), (z0 + 0.27, 0.14)], "MRW_Limestone", segs=10)
        self.add_cyl(uc, vc, 0.135, z0 + 0.22, z0 + 0.25, "MRW_Mulch", segs=10)
        # 5 curved woody stems branching outward with small soft rounded oval leaves
        for s in range(5):
            ang = 2.0 * math.pi * s / 5.0 + rng.uniform(-0.2, 0.2)
            lean = rng.uniform(0.08, 0.16)
            sh = h * rng.uniform(0.65, 0.95)
            u_top = uc + lean * math.cos(ang)
            v_top = vc + lean * math.sin(ang)
            # Stem as thin tapered cylinder approximated in 2 segments
            um, vm = (uc + u_top) * 0.5, (vc + v_top) * 0.5
            zm = z0 + 0.24 + (sh - 0.24) * 0.5
            self.add_cyl(uc + 0.02 * math.cos(ang), vc + 0.02 * math.sin(ang), 0.011, z0 + 0.23, zm, "MRW_Bark", segs=5, r_top=0.008)
            self.add_cyl(um, vm, 0.008, zm - 0.01, z0 + sh, "MRW_Bark", segs=5, r_top=0.005)
            # Soft rounded leaf spray at tip and mid-branch
            for lf in range(4):
                la = ang + (lf - 1.5) * 0.72
                lz = z0 + sh * rng.uniform(0.58, 0.98)
                lu = um + (u_top - um) * (0.4 + 0.2 * lf) + 0.055 * math.cos(la)
                lv = vm + (v_top - vm) * (0.4 + 0.2 * lf) + 0.055 * math.sin(la)
                self.add_lathe(lu, lv, [(lz - 0.02, 0.02), (lz, 0.055), (lz + 0.025, 0.042), (lz + 0.04, 0.01)],
                               "MRW_Foliage" if lf % 2 == 0 else "MRW_FoliageDark", segs=6)

    def build_object(self, collection, parent_obj):
        mesh = bpy.data.meshes.new(self.name)
        self.bm.to_mesh(mesh)
        self.bm.free()
        for m in self.mat_slots:
            mesh.materials.append(m)
        obj = bpy.data.objects.new(self.name, mesh)
        collection.objects.link(obj)
        obj.parent = parent_obj
        return obj


def _make_pbr(name, color, rough=0.65, metal=0.0, bump_scale=0.0, bump_str=0.0, brick=False, brick_col2=None,
              mortar_col=None, brick_vertical=True, brick_w=0.28, brick_h=0.085, wave=False, wave_scale=12.0, wave_dir="Z"):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metal
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    if brick or bump_scale > 0 or wave:
        tc = nt.nodes.new("ShaderNodeTexCoord")
        if brick:
            bt = nt.nodes.new("ShaderNodeTexBrick")
            bt.offset = 0.5
            bt.inputs["Color1"].default_value = (*color, 1.0)
            bt.inputs["Color2"].default_value = (*(brick_col2 or color), 1.0)
            bt.inputs["Mortar"].default_value = (*(mortar_col or (0.36, 0.34, 0.31)), 1.0)
            bt.inputs["Scale"].default_value = bump_scale or 1.0
            bt.inputs["Mortar Size"].default_value = 0.012
            bt.inputs["Mortar Smooth"].default_value = 0.15
            bt.inputs["Brick Width"].default_value = brick_w
            bt.inputs["Row Height"].default_value = brick_h
            if brick_vertical:
                # Map world (X+Y, Z) into TexBrick (X, Y) so EVERY vertical/sloped wall gets crisp HORIZONTAL courses!
                sep = nt.nodes.new("ShaderNodeSeparateXYZ")
                add_xy = nt.nodes.new("ShaderNodeMath")
                add_xy.operation = "ADD"
                comb = nt.nodes.new("ShaderNodeCombineXYZ")
                nt.links.new(tc.outputs["Object"], sep.inputs["Vector"])
                nt.links.new(sep.outputs["X"], add_xy.inputs[0])
                nt.links.new(sep.outputs["Y"], add_xy.inputs[1])
                nt.links.new(add_xy.outputs["Value"], comb.inputs["X"])
                nt.links.new(sep.outputs["Z"], comb.inputs["Y"])
                nt.links.new(comb.outputs["Vector"], bt.inputs["Vector"])
            else:
                nt.links.new(tc.outputs["Object"], bt.inputs["Vector"])
            nt.links.new(bt.outputs["Color"], bsdf.inputs["Base Color"])
            bump = nt.nodes.new("ShaderNodeBump")
            bump.inputs["Strength"].default_value = bump_str or 0.34
            bump.inputs["Distance"].default_value = 0.014
            nt.links.new(bt.outputs["Fac"], bump.inputs["Height"])
            nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
        elif wave:
            wt = nt.nodes.new("ShaderNodeTexWave")
            wt.wave_type = "BANDS"
            wt.bands_direction = wave_dir
            wt.inputs["Scale"].default_value = wave_scale
            wt.inputs["Distortion"].default_value = 0.35
            nt.links.new(tc.outputs["Object"], wt.inputs["Vector"])
            # Subtle warm color modulation for oak planks / siding courses
            mix_c = nt.nodes.new("ShaderNodeMix")
            mix_c.data_type = "RGBA"
            mix_c.inputs["Factor"].default_value = 0.14
            mix_c.inputs["A"].default_value = (*color, 1.0)
            mix_c.inputs["B"].default_value = (color[0] * 0.72, color[1] * 0.70, color[2] * 0.66, 1.0)
            nt.links.new(wt.outputs["Fac"], mix_c.inputs["Factor"])
            # Scale modulation gently via Math Multiply
            mul_f = nt.nodes.new("ShaderNodeMath")
            mul_f.operation = "MULTIPLY"
            mul_f.inputs[1].default_value = 0.18
            nt.links.new(wt.outputs["Fac"], mul_f.inputs[0])
            nt.links.new(mul_f.outputs["Value"], mix_c.inputs["Factor"])
            nt.links.new(mix_c.outputs["Result"], bsdf.inputs["Base Color"])
            bump = nt.nodes.new("ShaderNodeBump")
            bump.inputs["Strength"].default_value = bump_str or 0.20
            bump.inputs["Distance"].default_value = 0.010
            nt.links.new(wt.outputs["Fac"], bump.inputs["Height"])
            nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
        else:
            ns = nt.nodes.new("ShaderNodeTexNoise")
            ns.inputs["Scale"].default_value = bump_scale
            ns.inputs["Detail"].default_value = 6.0
            nt.links.new(tc.outputs["Object"], ns.inputs["Vector"])
            bump = nt.nodes.new("ShaderNodeBump")
            bump.inputs["Strength"].default_value = bump_str
            bump.inputs["Distance"].default_value = 0.01
            nt.links.new(ns.outputs["Fac"], bump.inputs["Height"])
            nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def _make_glass(name, frosted=False):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    if frosted:
        bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
        bsdf.inputs["Base Color"].default_value = (0.86, 0.90, 0.92, 1.0)
        bsdf.inputs["Roughness"].default_value = 0.42
        bsdf.inputs["Transmission Weight"].default_value = 0.52
        bsdf.inputs["IOR"].default_value = 1.48
        bsdf.inputs["Alpha"].default_value = 0.88
        nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    else:
        # Proven single-sheet Cycles-friendly architectural glazing (zero ray occlusion, realistic reflection!)
        geom = nt.nodes.new("ShaderNodeNewGeometry")
        lp = nt.nodes.new("ShaderNodeLightPath")
        transp = nt.nodes.new("ShaderNodeBsdfTransparent")
        transp.inputs["Color"].default_value = (0.94, 0.97, 0.99, 1.0)
        gloss = nt.nodes.new("ShaderNodeBsdfGlossy")
        gloss.inputs["Color"].default_value = (0.82, 0.88, 0.93, 1.0)
        gloss.inputs["Roughness"].default_value = 0.05
        fres = nt.nodes.new("ShaderNodeFresnel")
        fres.inputs["IOR"].default_value = 1.45
        mix_front = nt.nodes.new("ShaderNodeMixShader")
        nt.links.new(fres.outputs["Fac"], mix_front.inputs["Fac"])
        nt.links.new(transp.outputs["BSDF"], mix_front.inputs[1])
        nt.links.new(gloss.outputs["BSDF"], mix_front.inputs[2])
        # Backfacing or shadow/diffuse rays pass cleanly through Transparent BSDF
        math_or = nt.nodes.new("ShaderNodeMath")
        math_or.operation = "MAXIMUM"
        nt.links.new(geom.outputs["Backfacing"], math_or.inputs[0])
        nt.links.new(lp.outputs["Is Shadow Ray"], math_or.inputs[1])
        mix_final = nt.nodes.new("ShaderNodeMixShader")
        nt.links.new(math_or.outputs["Value"], mix_final.inputs["Fac"])
        nt.links.new(mix_front.outputs["Shader"], mix_final.inputs[1])
        nt.links.new(transp.outputs["BSDF"], mix_final.inputs[2])
        nt.links.new(mix_final.outputs["Shader"], out.inputs["Surface"])
    return mat


def _make_tex_mat(name, filename, alpha_cutout=False, rough=0.45, emit_str=0.0):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = rough
    tex = nt.nodes.new("ShaderNodeTexImage")
    img_path = TEX_DIR / filename
    img = bpy.data.images.load(str(img_path), check_existing=True)
    img.pack()
    tex.image = img
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    if emit_str > 0.0:
        nt.links.new(tex.outputs["Color"], bsdf.inputs["Emission Color"])
        bsdf.inputs["Emission Strength"].default_value = emit_str
    if alpha_cutout:
        nt.links.new(tex.outputs["Alpha"], bsdf.inputs["Alpha"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def build_materials():
    m = {}
    # Exterior architectural palette matching official_house_front_photo.jpg + gallery_01.jpg + gallery_06.jpeg
    m["MRW_Stucco"] = _make_pbr("MRW_Stucco", (0.74, 0.64, 0.52), rough=0.86, bump_scale=38.0, bump_str=0.14)
    m["MRW_NorthSiding"] = _make_pbr("MRW_NorthSiding", (0.76, 0.68, 0.58), rough=0.80, wave=True, wave_scale=9.5, wave_dir="Z", bump_str=0.22)
    m["MRW_DarkBrick"] = _make_pbr("MRW_DarkBrick", (0.21, 0.085, 0.062), rough=0.84, brick=True, brick_vertical=True,
                                   brick_col2=(0.13, 0.055, 0.042), mortar_col=(0.42, 0.39, 0.35),
                                   bump_scale=1.0, brick_w=0.26, brick_h=0.075, bump_str=0.42)
    m["MRW_HearthBrick"] = _make_pbr("MRW_HearthBrick", (0.29, 0.115, 0.075), rough=0.82, brick=True, brick_vertical=True,
                                     brick_col2=(0.19, 0.075, 0.052), mortar_col=(0.52, 0.48, 0.43),
                                     bump_scale=1.0, brick_w=0.24, brick_h=0.072, bump_str=0.42)
    m["MRW_TudorTimber"] = _make_pbr("MRW_TudorTimber", (0.15, 0.055, 0.038), rough=0.66, bump_scale=22.0, bump_str=0.16)
    m["MRW_Limestone"] = _make_pbr("MRW_Limestone", (0.62, 0.57, 0.49), rough=0.82, bump_scale=24.0, bump_str=0.18)
    m["MRW_RoofShingle"] = _make_pbr("MRW_RoofShingle", (0.105, 0.060, 0.044), rough=0.86, brick=True, brick_vertical=True,
                                     brick_col2=(0.075, 0.042, 0.030), mortar_col=(0.040, 0.024, 0.018),
                                     bump_scale=1.0, brick_w=0.38, brick_h=0.125, bump_str=0.46)
    m["MRW_FlatRoof"] = _make_pbr("MRW_FlatRoof", (0.76, 0.76, 0.74), rough=0.78, bump_scale=16.0, bump_str=0.08)
    m["MRW_DarkMetal"] = _make_pbr("MRW_DarkMetal", (0.09, 0.075, 0.068), rough=0.36, metal=0.80)
    m["MRW_Concrete"] = _make_pbr("MRW_Concrete", (0.50, 0.48, 0.44), rough=0.88, bump_scale=28.0, bump_str=0.14)
    m["MRW_ParkingPad"] = _make_pbr("MRW_ParkingPad", (0.44, 0.42, 0.39), rough=0.92, bump_scale=42.0, bump_str=0.22)
    m["MRW_RailTie"] = _make_pbr("MRW_RailTie", (0.12, 0.09, 0.07), rough=0.90, bump_scale=18.0, bump_str=0.28)
    m["MRW_RedBench"] = _make_pbr("MRW_RedBench", (0.54, 0.065, 0.050), rough=0.44)
    m["MRW_DoorWood"] = _make_pbr("MRW_DoorWood", (0.18, 0.085, 0.042), rough=0.46, wave=True, wave_scale=16.0, wave_dir="Y", bump_str=0.18)
    m["MRW_GlassExt"] = _make_glass("MRW_GlassExt", frosted=False)
    m["MRW_GlassFrosted"] = _make_glass("MRW_GlassFrosted", frosted=True)

    # Interior & site materials
    m["MRW_PlasterInt"] = _make_pbr("MRW_PlasterInt", (0.82, 0.78, 0.71), rough=0.82, bump_scale=35.0, bump_str=0.04)
    m["MRW_CeilingWhite"] = _make_pbr("MRW_CeilingWhite", (0.88, 0.87, 0.84), rough=0.85)
    m["MRW_OakFloor"] = _make_pbr("MRW_OakFloor", (0.36, 0.21, 0.105), rough=0.42, wave=True, wave_scale=4.5, wave_dir="X", bump_str=0.12)
    m["MRW_OakFurn"] = _make_pbr("MRW_OakFurn", (0.28, 0.155, 0.08), rough=0.44, bump_scale=24.0, bump_str=0.08)
    m["MRW_DarkWood"] = _make_pbr("MRW_DarkWood", (0.15, 0.082, 0.048), rough=0.46)
    m["MRW_TileFloor"] = _make_pbr("MRW_TileFloor", (0.68, 0.66, 0.62), rough=0.36, brick=True, brick_vertical=False,
                                   brick_col2=(0.64, 0.62, 0.58), mortar_col=(0.48, 0.47, 0.45),
                                   bump_scale=1.0, brick_w=0.35, brick_h=0.35, bump_str=0.12)
    m["MRW_TileWall"] = _make_pbr("MRW_TileWall", (0.84, 0.85, 0.83), rough=0.28, brick=True, brick_vertical=True,
                                  brick_col2=(0.80, 0.82, 0.80), mortar_col=(0.64, 0.64, 0.63),
                                  bump_scale=1.0, brick_w=0.22, brick_h=0.11, bump_str=0.12)
    m["MRW_Carpet"] = _make_pbr("MRW_Carpet", (0.28, 0.25, 0.22), rough=0.92, bump_scale=55.0, bump_str=0.18)
    m["MRW_Quartz"] = _make_pbr("MRW_Quartz", (0.84, 0.82, 0.78), rough=0.24)
    m["MRW_Stainless"] = _make_pbr("MRW_Stainless", (0.72, 0.74, 0.76), rough=0.26, metal=0.92)
    m["MRW_Chrome"] = _make_pbr("MRW_Chrome", (0.82, 0.84, 0.86), rough=0.16, metal=0.96)
    m["MRW_Brass"] = _make_pbr("MRW_Brass", (0.76, 0.58, 0.24), rough=0.28, metal=0.88)
    m["MRW_Porcelain"] = _make_pbr("MRW_Porcelain", (0.91, 0.91, 0.90), rough=0.14)
    m["MRW_Mirror"] = _make_pbr("MRW_Mirror", (0.88, 0.90, 0.92), rough=0.03, metal=0.98)
    m["MRW_PoolFelt"] = _make_pbr("MRW_PoolFelt", (0.035, 0.22, 0.095), rough=0.88, bump_scale=60.0, bump_str=0.06)
    m["MRW_SofaLeather"] = _make_pbr("MRW_SofaLeather", (0.20, 0.095, 0.055), rough=0.46, bump_scale=30.0, bump_str=0.08)
    m["MRW_SofaFabric"] = _make_pbr("MRW_SofaFabric", (0.18, 0.23, 0.28), rough=0.86, bump_scale=45.0, bump_str=0.10)
    m["MRW_BeddingNavy"] = _make_pbr("MRW_BeddingNavy", (0.09, 0.15, 0.27), rough=0.86)
    m["MRW_BeddingBurgundy"] = _make_pbr("MRW_BeddingBurgundy", (0.32, 0.08, 0.09), rough=0.86)
    m["MRW_BeddingForest"] = _make_pbr("MRW_BeddingForest", (0.09, 0.21, 0.13), rough=0.86)
    m["MRW_BeddingCream"] = _make_pbr("MRW_BeddingCream", (0.86, 0.84, 0.78), rough=0.84)
    m["MRW_BlackMatte"] = _make_pbr("MRW_BlackMatte", (0.045, 0.045, 0.050), rough=0.52)
    m["MRW_RunnerRed"] = _make_pbr("MRW_RunnerRed", (0.40, 0.08, 0.085), rough=0.82)
    m["MRW_BookBlue"] = _make_pbr("MRW_BookBlue", (0.10, 0.20, 0.40), rough=0.72)
    m["MRW_BookGold"] = _make_pbr("MRW_BookGold", (0.64, 0.48, 0.16), rough=0.68)
    m["MRW_BookRed"] = _make_pbr("MRW_BookRed", (0.44, 0.10, 0.10), rough=0.72)
    m["MRW_Foliage"] = _make_pbr("MRW_Foliage", (0.10, 0.21, 0.075), rough=0.78, bump_scale=40.0, bump_str=0.16)
    m["MRW_FoliageDark"] = _make_pbr("MRW_FoliageDark", (0.065, 0.145, 0.050), rough=0.80, bump_scale=40.0, bump_str=0.16)
    m["MRW_Mulch"] = _make_pbr("MRW_Mulch", (0.11, 0.07, 0.045), rough=0.94, bump_scale=50.0, bump_str=0.28)
    m["MRW_Bark"] = _make_pbr("MRW_Bark", (0.16, 0.11, 0.075), rough=0.90, bump_scale=24.0, bump_str=0.26)
    m["MRW_Lawn"] = _make_pbr("MRW_Lawn", (0.16, 0.25, 0.095), rough=0.92, bump_scale=45.0, bump_str=0.16)
    m["MRW_FireGlow"] = _make_pbr("MRW_FireGlow", (0.85, 0.36, 0.06), rough=0.40)
    m["MRW_FireGlow"].node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value = (1.0, 0.44, 0.08, 1.0)
    m["MRW_FireGlow"].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 4.0
    m["MRW_LampShade"] = _make_pbr("MRW_LampShade", (0.96, 0.90, 0.76), rough=0.35)
    m["MRW_LampShade"].node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value = (1.0, 0.91, 0.72, 1.0)
    m["MRW_LampShade"].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 2.4
    m["MRW_EmeraldShade"] = _make_pbr("MRW_EmeraldShade", (0.04, 0.34, 0.14), rough=0.18)
    m["MRW_EmeraldShade"].node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value = (0.08, 0.42, 0.18, 1.0)
    m["MRW_EmeraldShade"].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 0.65

    # 12 bespoke packed RGBA textures
    m["MRW_Tex_GableSign"] = _make_tex_mat("MRW_Tex_GableSign", "marwood_gable_sign.png", alpha_cutout=True, rough=0.68)
    m["MRW_Tex_FrontPlaque"] = _make_tex_mat("MRW_Tex_FrontPlaque", "marwood_front_plaque.png", rough=0.35)
    m["MRW_Tex_USFlag"] = _make_tex_mat("MRW_Tex_USFlag", "us_flag_texture.png", rough=0.80)
    m["MRW_Tex_CrestBanner"] = _make_tex_mat("MRW_Tex_CrestBanner", "marwood_crest_banner.png", rough=0.72)
    m["MRW_Tex_Composite"] = _make_tex_mat("MRW_Tex_Composite", "marwood_composite_board.png", rough=0.38)
    m["MRW_Tex_DutyRoster"] = _make_tex_mat("MRW_Tex_DutyRoster", "marwood_duty_roster.png", rough=0.28)
    m["MRW_Tex_Whiteboard"] = _make_tex_mat("MRW_Tex_Whiteboard", "marwood_study_whiteboard.png", rough=0.22)
    m["MRW_Tex_CAD"] = _make_tex_mat("MRW_Tex_CAD", "marwood_cad_monitor.png", rough=0.18, emit_str=0.85)
    m["MRW_Tex_TV"] = _make_tex_mat("MRW_Tex_TV", "marwood_tv_purdue.png", rough=0.16, emit_str=0.75)
    m["MRW_Tex_Rug"] = _make_tex_mat("MRW_Tex_Rug", "marwood_tudor_rug.png", rough=0.90)
    m["MRW_Tex_PurdueArt"] = _make_tex_mat("MRW_Tex_PurdueArt", "marwood_purdue_art.png", rough=0.36)
    m["MRW_Tex_DormPoster"] = _make_tex_mat("MRW_Tex_DormPoster", "marwood_dorm_poster.png", rough=0.36)
    return m
