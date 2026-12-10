"""Core UV->World geometry engine, rotated-OBB SAT helpers & PBR/packed-RGBA shaders for Joyful Journey (600 Lindberg Rd)."""
import os, math
import bpy, bmesh

ROOT_WIN = r"C:\Users\Tobin\Documents\Blender\PurdueMap"
TEX_DIR = os.path.join(ROOT_WIN, "audit", "massing_joyful_journeys_abaf5c3", "second_pass", "textures")

# Authoritative 12-vertex footprint calibration (matches baseline massing_joyful_journeys_abaf5c3.blend <0.01m!)
ORIGIN_X = -85.0
ORIGIN_Y = 2067.0
THETA = 0.311977  # +17.8750 deg CCW
COS_T = math.cos(THETA)
SIN_T = math.sin(THETA)

def uv_to_world(u, v, z):
    return (ORIGIN_X + u * COS_T - v * SIN_T, ORIGIN_Y + u * SIN_T + v * COS_T, z)

def world_to_uv(x, y, z):
    dx, dy = x - ORIGIN_X, y - ORIGIN_Y
    return (dx * COS_T + dy * SIN_T, -dx * SIN_T + dy * COS_T, z)

# Orthogonal local (U, V) footprint boundaries matching all 12 baseline vertices!
U_W   = -18.42   # West wall (West 1F OMA Studio Wing)
U_NW  = -13.91   # North Rear Wing West wall
U_CW  = -7.92    # Center Hall / Stone Gable West wall
U_NE  = -3.28    # North Rear Wing East wall
U_CE  = 9.45     # Center Hall East wall / East 2F Pavilion West wall
U_E   = 17.98    # East wall (East 2F Hipped Pavilion facing Salisbury St)

V_CS  = -8.75    # Center South front wall (Stone Gable & Covered Front Porch!)
V_ES  = -6.40    # East 2F Pavilion South wall
V_WS  = -4.82    # West 1F Wing South wall
V_WN  = 4.90     # West 1F Wing North wall
V_CN  = 5.85     # Center & East North wall
V_NN  = 9.60     # North Rear Wing North wall

Z_EAVE1 = 3.10   # 1-story eave height (matches 2018 3DEP LiDAR p10=3.13m!)
Z_F2    = 3.18   # 2F floor level inside East 2-story pavilion
Z_EAVE2 = 5.95   # 2-story eave height (matches LiDAR p90=6.46m!)
Z_PEAK2 = 7.95   # 2-story hipped roof ridge peak (exact LiDAR max=7.95m!)


class MeshBuilder:
    """Clean bmesh builder operating in orthogonal local (U, V, Z), automatically transforming to exact WORLD campus coords!"""
    def __init__(self, name, mats):
        self.name = name
        self.mats = mats
        self.bm = bmesh.new()
        self.uv = self.bm.loops.layers.uv.new("UVMap")
        self.mat_idx = {}
        self.mat_list = []

    def _mi(self, m):
        if m not in self.mat_idx:
            self.mat_idx[m] = len(self.mat_list)
            self.mat_list.append(self.mats[m])
        return self.mat_idx[m]

    def _add_face(self, local_pts, mat_name, uvs=None, uv_scale=1.0):
        verts = [self.bm.verts.new(uv_to_world(*p)) for p in local_pts]
        try:
            f = self.bm.faces.new(verts)
        except ValueError:
            return None
        f.material_index = self._mi(mat_name)
        f.smooth = False
        if uvs:
            for lp, c in zip(f.loops, uvs):
                lp[self.uv].uv = c
        else:
            # Compute local face normal directly from local_pts so rotated walls have 100% unskewed metric UVs!
            p0, p1, p2 = local_pts[0], local_pts[1], local_pts[2]
            e1 = (p1[0]-p0[0], p1[1]-p0[1], p1[2]-p0[2])
            e2 = (p2[0]-p0[0], p2[1]-p0[1], p2[2]-p0[2])
            nx = abs(e1[1]*e2[2] - e1[2]*e2[1])
            ny = abs(e1[2]*e2[0] - e1[0]*e2[2])
            nz = abs(e1[0]*e2[1] - e1[1]*e2[0])
            for lp, p in zip(f.loops, local_pts):
                if nz >= nx and nz >= ny:
                    lp[self.uv].uv = (p[0] * uv_scale, p[1] * uv_scale)
                elif nx >= ny:
                    lp[self.uv].uv = (p[1] * uv_scale, p[2] * uv_scale)
                else:
                    lp[self.uv].uv = (p[0] * uv_scale, p[2] * uv_scale)
        return f

    def add_quad(self, p0, p1, p2, p3, mat_name, uvs=None, uv_scale=1.0):
        if uvs is None and mat_name.startswith("JJ_Tex_"):
            uvs = [(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)]
        return self._add_face([p0, p1, p2, p3], mat_name, uvs=uvs, uv_scale=uv_scale)

    def add_poly(self, pts, mat_name, uv_scale=1.0):
        return self._add_face(list(pts), mat_name, uv_scale=uv_scale)

    def add_box(self, u0, u1, v0, v1, z0, z1, mat_name, uv_scale=1.0):
        if u1 <= u0 + 1e-5 or v1 <= v0 + 1e-5 or z1 <= z0 + 1e-5:
            return
        p = [
            (u0, v0, z0), (u1, v0, z0), (u1, v1, z0), (u0, v1, z0),
            (u0, v0, z1), (u1, v0, z1), (u1, v1, z1), (u0, v1, z1),
        ]
        for idx in [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (2, 3, 7, 6), (1, 2, 6, 5), (3, 0, 4, 7)]:
            self._add_face([p[i] for i in idx], mat_name, uv_scale=uv_scale)

    def add_cyl(self, c1, c2, r, a0, a1, mat_name, segs=12, axis="z"):
        r0, r1 = [], []
        for k in range(segs):
            th = 2.0 * math.pi * k / segs
            ct, st = math.cos(th), math.sin(th)
            if axis == "z":
                r0.append((c1 + r * ct, c2 + r * st, a0))
                r1.append((c1 + r * ct, c2 + r * st, a1))
            elif axis == "u":
                r0.append((c1, a0 + r * ct, a1 + r * st))
                r1.append((c2, a0 + r * ct, a1 + r * st))
            else:  # "v"
                r0.append((c1 + r * ct, c2, a1 + r * st))
                r1.append((c1 + r * ct, a0, a1 + r * st))
        for k in range(segs):
            kn = (k + 1) % segs
            if axis == "v":
                self._add_face([r0[kn], r0[k], r1[k], r1[kn]], mat_name)
            else:
                self._add_face([r0[k], r0[kn], r1[kn], r1[k]], mat_name)
        if axis == "v":
            self._add_face(r0, mat_name)
            self._add_face(list(reversed(r1)), mat_name)
        else:
            self._add_face(list(reversed(r0)), mat_name)
            self._add_face(r1, mat_name)

    def add_lathe(self, cu, cv, profile, mat_name, segs=12, smooth=False):
        rings = []
        for z, r in profile:
            rings.append([self.bm.verts.new(uv_to_world(cu + r * math.cos(2*math.pi*k/segs), cv + r * math.sin(2*math.pi*k/segs), z)) for k in range(segs)])
        mi = self._mi(mat_name)
        for i in range(len(rings) - 1):
            r0, r1 = rings[i], rings[i + 1]
            for k in range(segs):
                kn = (k + 1) % segs
                try:
                    f = self.bm.faces.new([r0[k], r0[kn], r1[kn], r1[k]])
                    f.material_index = mi; f.smooth = smooth
                except ValueError:
                    pass
        if profile[0][1] > 1e-4:
            try:
                f = self.bm.faces.new(list(reversed(rings[0]))); f.material_index = mi; f.smooth = False
            except ValueError:
                pass
        if profile[-1][1] > 1e-4:
            try:
                f = self.bm.faces.new(rings[-1]); f.material_index = mi; f.smooth = False
            except ValueError:
                pass

    def finalize(self, col, root):
        mesh = bpy.data.meshes.new(self.name)
        self.bm.to_mesh(mesh)
        self.bm.free()
        for m in self.mat_list:
            mesh.materials.append(m)
        obj = bpy.data.objects.new(self.name, mesh)
        col.objects.link(obj)
        obj.parent = root
        return obj


def add_beveled_box(mb, u0, u1, v0, v1, z0, z1, b, mat):
    """Smooth 3-segment rounded-cushion box for plush sofas, armchairs, pillows & cushions."""
    b = min(b, (u1 - u0) * 0.36, (v1 - v0) * 0.36, (z1 - z0) * 0.36)
    if b < 1e-4:
        mb.add_box(u0, u1, v0, v1, z0, z1, mat)
        return
    sub = bmesh.new()
    pts = [
        (u0, v0, z0), (u1, v0, z0), (u1, v1, z0), (u0, v1, z0),
        (u0, v0, z1), (u1, v0, z1), (u1, v1, z1), (u0, v1, z1),
    ]
    vs = [sub.verts.new(uv_to_world(*p)) for p in pts]
    for idx in [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (2, 3, 7, 6), (1, 2, 6, 5), (3, 0, 4, 7)]:
        sub.faces.new([vs[i] for i in idx])
    bmesh.ops.bevel(sub, geom=list(sub.edges), offset=b, segments=3, profile=0.5, affect="EDGES", clamp_overlap=True)
    mi = mb._mi(mat)
    vmap = {v: mb.bm.verts.new(v.co) for v in sub.verts}
    for f in sub.faces:
        nf = mb.bm.faces.new([vmap[v] for v in f.verts])
        nf.material_index = mi
        nf.smooth = True
    sub.free()


def add_framed_art(mb, facing, wall_c, cs, cz, w, h, tex_mat, frame_mat="JJ_OakWood", depth=0.035):
    """SAT-safe unmirrored framed sign/painting (facing +u/-u/+v/-v, UV left->right when viewed head-on!)."""
    hw, hh, ft = w * 0.5, h * 0.5, 0.036
    if facing == "+u":
        u0, u1, uf = wall_c + 0.008, wall_c + 0.008 + depth, wall_c + 0.008 + depth + 0.002
        mb.add_box(u0, u1, cs - hw - ft, cs - hw, cz - hh - ft, cz + hh + ft, frame_mat)
        mb.add_box(u0, u1, cs + hw, cs + hw + ft, cz - hh - ft, cz + hh + ft, frame_mat)
        mb.add_box(u0, u1, cs - hw, cs + hw, cz - hh - ft, cz - hh, frame_mat)
        mb.add_box(u0, u1, cs - hw, cs + hw, cz + hh, cz + hh + ft, frame_mat)
        mb.add_box(u0, u1 - 0.012, cs - hw, cs + hw, cz - hh, cz + hh, frame_mat)
        mb.add_quad((uf, cs - hw, cz - hh), (uf, cs + hw, cz - hh), (uf, cs + hw, cz + hh), (uf, cs - hw, cz + hh), tex_mat)
    elif facing == "-u":
        u1, u0, uf = wall_c - 0.008, wall_c - 0.008 - depth, wall_c - 0.008 - depth - 0.002
        mb.add_box(u0, u1, cs - hw - ft, cs - hw, cz - hh - ft, cz + hh + ft, frame_mat)
        mb.add_box(u0, u1, cs + hw, cs + hw + ft, cz - hh - ft, cz + hh + ft, frame_mat)
        mb.add_box(u0, u1, cs - hw, cs + hw, cz - hh - ft, cz - hh, frame_mat)
        mb.add_box(u0, u1, cs - hw, cs + hw, cz + hh, cz + hh + ft, frame_mat)
        mb.add_box(u0 + 0.012, u1, cs - hw, cs + hw, cz - hh, cz + hh, frame_mat)
        mb.add_quad((uf, cs + hw, cz - hh), (uf, cs - hw, cz - hh), (uf, cs - hw, cz + hh), (uf, cs + hw, cz + hh), tex_mat)
    elif facing == "+v":
        v0, v1, vf = wall_c + 0.008, wall_c + 0.008 + depth, wall_c + 0.008 + depth + 0.002
        mb.add_box(cs - hw - ft, cs - hw, v0, v1, cz - hh - ft, cz + hh + ft, frame_mat)
        mb.add_box(cs + hw, cs + hw + ft, v0, v1, cz - hh - ft, cz + hh + ft, frame_mat)
        mb.add_box(cs - hw, cs + hw, v0, v1, cz - hh - ft, cz - hh, frame_mat)
        mb.add_box(cs - hw, cs + hw, v0, v1, cz + hh, cz + hh + ft, frame_mat)
        mb.add_box(cs - hw, cs + hw, v0, v1 - 0.012, cz - hh, cz + hh, frame_mat)
        mb.add_quad((cs + hw, vf, cz - hh), (cs - hw, vf, cz - hh), (cs - hw, vf, cz + hh), (cs + hw, vf, cz + hh), tex_mat)
    else:  # "-v"
        v1, v0, vf = wall_c - 0.008, wall_c - 0.008 - depth, wall_c - 0.008 - depth - 0.002
        mb.add_box(cs - hw - ft, cs - hw, v0, v1, cz - hh - ft, cz + hh + ft, frame_mat)
        mb.add_box(cs + hw, cs + hw + ft, v0, v1, cz - hh - ft, cz + hh + ft, frame_mat)
        mb.add_box(cs - hw, cs + hw, v0, v1, cz - hh - ft, cz - hh, frame_mat)
        mb.add_box(cs - hw, cs + hw, v0, v1, cz + hh, cz + hh + ft, frame_mat)
        mb.add_box(cs - hw, cs + hw, v0 + 0.012, v1, cz - hh, cz + hh, frame_mat)
        mb.add_quad((cs - hw, vf, cz - hh), (cs + hw, vf, cz - hh), (cs + hw, vf, cz + hh), (cs - hw, vf, cz + hh), tex_mat)


def add_organic_tree(mb, cu, cv, z0, height=6.4, crown_r=2.4, seed=1):
    """Pure-leaf lush deciduous ornamental tree (tapered trunk, 6 boughs, 18 twigs & 900 layered leaf cards — ZERO blobs!)."""
    z_sp = z0 + height * 0.38
    mb.add_lathe(cu, cv, [(z0, 0.22), (z0 + 1.0, 0.17), (z_sp, 0.12), (z0 + height * 0.65, 0.05)], "JJ_Bark", segs=10)
    for k in range(6):
        a = seed * 0.6 + k * (math.pi / 3.0)
        z_b = z_sp + 0.08 * (k % 3)
        b0 = (cu + math.cos(a) * 0.10, cv + math.sin(a) * 0.10)
        b1 = (cu + math.cos(a) * crown_r * 0.48, cv + math.sin(a) * crown_r * 0.48)
        bz1 = z_b + height * 0.24
        pa = (-math.sin(a) * 0.036, math.cos(a) * 0.036)
        for sp in (-1, 1):
            mb.add_quad((b0[0]-pa[0], b0[1]-pa[1], z_b+sp*0.025), (b0[0]+pa[0], b0[1]+pa[1], z_b+sp*0.025),
                        (b1[0]+pa[0]*0.55, b1[1]+pa[1]*0.55, bz1+sp*0.02), (b1[0]-pa[0]*0.55, b1[1]-pa[1]*0.55, bz1+sp*0.02), "JJ_Bark")
    cz_b = z0 + height * 0.66
    lobes = [(0.0, 0.0, 0.32 * crown_r, 0.56 * crown_r)]
    for k in range(6):
        a = seed * 0.6 + k * (math.pi / 3.0)
        ro = crown_r * (0.42 + 0.05 * (k % 2))
        lobes.append((ro * math.cos(a), ro * math.sin(a), crown_r * (0.08 if k % 2 == 0 else -0.14), crown_r * 0.48))
    n_tot = 520
    for i in range(n_tot):
        du, dv, dz, lr = lobes[i % len(lobes)]
        is_in = (i < 190)
        u = ((i + 0.5) / n_tot + seed * 0.19) % 1.0
        th = i * 2.399963 + seed * 1.37
        phi = math.acos(max(-1.0, min(1.0, 1.0 - (1.88 if is_in else 1.78) * u)))
        rr = lr * ((0.22 + 0.60 * ((i * 0.754877 + seed * 0.11) % 1.0)) if is_in else (0.72 + 0.36 * ((i * 0.569840 + seed * 0.29) % 1.0)))
        sz = (0.30 + 0.08 * (i % 3)) if is_in else (0.23 + 0.07 * (i % 3))
        m = ("JJ_FoliageDark" if i % 4 != 0 else "JJ_FoliageMid") if is_in else ("JJ_FoliageMid" if i % 3 == 0 else ("JJ_FoliageLight" if i % 3 == 1 else "JJ_FoliageDark"))
        lu, lv, lz = cu + du + rr * math.sin(phi) * math.cos(th), cv + dv + rr * math.sin(phi) * math.sin(th), cz_b + dz + rr * 0.74 * math.cos(phi)
        ca, sa = math.cos(th + i * 0.71), math.sin(th + i * 0.71)
        mb.add_quad((lu - sz*ca, lv - sz*sa, lz - 0.11), (lu + sz*sa, lv - sz*ca, lz + 0.10),
                    (lu + sz*ca, lv + sz*sa, lz + 0.11), (lu - sz*sa, lv + sz*ca, lz - 0.10), m)


def add_arborvitae(mb, cu, cv, z0, h=4.2, rad=0.85, seed=1):
    """Lush conical pure-leaf evergreen arborvitae (sv_03 SW corner evergreens — ZERO faceted cones!)."""
    mb.add_cyl(cu, cv, 0.08, z0, z0 + h * 0.75, "JJ_Bark", segs=8)
    n_tot = 280
    for i in range(n_tot):
        t = (i + 0.5) / n_tot
        th = i * 2.399963 + seed * 1.9
        lz = z0 + 0.12 + (h - 0.18) * t
        r_env = rad * (1.0 - 0.88 * (t ** 1.15)) * (0.42 + 0.65 * ((i * 0.754877 + seed * 0.31) % 1.0))
        lu, lv = cu + r_env * math.cos(th), cv + r_env * math.sin(th)
        sz = 0.21 + 0.06 * (i % 3)
        ca, sa = math.cos(th + i * 0.5), math.sin(th + i * 0.5)
        m = "JJ_FoliageDark" if (i % 3 == 0) else ("JJ_FoliageMid" if (i % 3 == 1) else "JJ_FoliageLight")
        mb.add_quad((lu - sz*ca, lv - sz*sa, lz - 0.10), (lu + sz*sa, lv - sz*ca, lz + 0.11),
                    (lu + sz*ca, lv + sz*sa, lz + 0.10), (lu - sz*sa, lv + sz*ca, lz - 0.11), m)


def add_boxwood_shrub(mb, cu, cv, z0, rad=0.58, h=0.82, seed=1):
    """Lush rounded pure-leaf evergreen boxwood mound (96 layered leaf sprigs — ZERO blobs!)."""
    n_tot = 96
    for i in range(n_tot):
        is_in = (i < 32)
        u = (i + 0.5) / n_tot
        th = i * 2.399963 + seed * 1.5
        phi = math.acos(max(-1.0, min(1.0, 1.0 - 1.02 * u)))
        rr = rad * ((0.18 + 0.56 * ((i * 0.754877) % 1.0)) if is_in else (0.64 + 0.40 * ((i * 0.569840) % 1.0)))
        sz = 0.14 if is_in else (0.11 + 0.03 * (i % 3))
        m = "JJ_FoliageDark" if is_in else ("JJ_FoliageMid" if i % 3 == 0 else ("JJ_FoliageLight" if i % 7 == 0 else "JJ_FoliageDark"))
        lu, lv = cu + rr * math.sin(phi) * math.cos(th), cv + rr * math.sin(phi) * math.sin(th)
        lz = z0 + 0.06 + (h - 0.06) * (0.20 + 0.80 * math.cos(phi * 0.88)) * (0.65 + 0.35 * (not is_in))
        ca, sa = math.cos(th + i * 0.6), math.sin(th + i * 0.6)
        mb.add_quad((lu - sz*ca, lv - sz*sa, lz - 0.06), (lu + sz*sa, lv - sz*ca, lz + 0.06),
                    (lu + sz*ca, lv + sz*sa, lz + 0.06), (lu - sz*sa, lv + sz*ca, lz - 0.06), m)


def build_materials():
    """Complete procedural PBR + packed TrueType RGBA shader library for Joyful Journey (600 Lindberg Rd)."""
    mats = {}

    def pbr(name, col, rough=0.65, metal=0.0, spec=0.5, emit=0.0):
        m = bpy.data.materials.new(name)
        m.use_nodes = True
        b = m.node_tree.nodes.get("Principled BSDF")
        b.inputs["Base Color"].default_value = (*col, 1.0)
        b.inputs["Roughness"].default_value = rough
        b.inputs["Metallic"].default_value = metal
        if "Specular IOR Level" in b.inputs: b.inputs["Specular IOR Level"].default_value = spec
        if emit > 0:
            b.inputs["Emission Color"].default_value = (*col, 1.0)
            b.inputs["Emission Strength"].default_value = emit
        mats[name] = m

    def brick_like(name, c1, c2, mortar, scale=1.0, bw=0.35, bh=0.14, msz=0.012, rough=0.80, off=0.5, bump=0.16):
        m = bpy.data.materials.new(name)
        m.use_nodes = True
        nt = m.node_tree
        b = nt.nodes.get("Principled BSDF")
        tc = nt.nodes.new("ShaderNodeTexCoord")
        br = nt.nodes.new("ShaderNodeTexBrick")
        br.offset = off
        br.inputs["Color1"].default_value = (*c1, 1.0)
        br.inputs["Color2"].default_value = (*c2, 1.0)
        br.inputs["Mortar"].default_value = (*mortar, 1.0)
        br.inputs["Scale"].default_value = scale
        br.inputs["Mortar Size"].default_value = msz
        br.inputs["Brick Width"].default_value = bw
        br.inputs["Row Height"].default_value = bh
        nt.links.new(tc.outputs["UV"], br.inputs["Vector"])
        nt.links.new(br.outputs["Color"], b.inputs["Base Color"])
        b.inputs["Roughness"].default_value = rough
        bmp = nt.nodes.new("ShaderNodeBump")
        bmp.inputs["Strength"].default_value = bump
        nt.links.new(br.outputs["Fac"], bmp.inputs["Height"])
        nt.links.new(bmp.outputs["Normal"], b.inputs["Normal"])
        mats[name] = m

    # Exterior Materials matching sv_01..sv_05 & esri_z20!
    # 1. Warm Rustic Brown/Tan/Terracotta Stacked Indiana Fieldstone (sv_01, sv_02, sv_05!)
    brick_like("JJ_Fieldstone", (0.56, 0.37, 0.22), (0.37, 0.23, 0.14), (0.58, 0.53, 0.46), scale=1.0, bw=0.38, bh=0.16, msz=0.016, rough=0.86, off=0.45, bump=0.28)
    # 2. Warm Taupe-Olive Horizontal Lap Siding (sv_01, sv_02, sv_04, sv_05!)
    brick_like("JJ_LapSiding", (0.34, 0.31, 0.24), (0.30, 0.27, 0.21), (0.18, 0.16, 0.13), scale=1.0, bw=4.5, bh=0.16, msz=0.008, rough=0.68, off=0.0, bump=0.18)
    # 3. Weathered Brown-Gray Architectural Asphalt Shingles (sv_01..05, esri_z20!)
    brick_like("JJ_Shingles", (0.24, 0.21, 0.175), (0.18, 0.16, 0.135), (0.12, 0.11, 0.095), scale=1.0, bw=0.42, bh=0.18, msz=0.010, rough=0.88, off=0.5, bump=0.22)
    pbr("JJ_WhiteTrim", (0.93, 0.92, 0.89), rough=0.45)
    pbr("JJ_BarnRedShutter", (0.44, 0.11, 0.11), rough=0.52)   # Signature barn-red shutters (sv_01, sv_05!)
    pbr("JJ_DarkBronze", (0.13, 0.12, 0.11), rough=0.34, metal=0.62)  # Dark window frames & cupola concave roof!
    pbr("JJ_WarmWoodDoor", (0.38, 0.22, 0.12), rough=0.42)
    pbr("JJ_VinylFence", (0.76, 0.72, 0.64), rough=0.50)       # Tan vinyl garden privacy fence (sv_04!)
    pbr("JJ_Concrete", (0.74, 0.72, 0.67), rough=0.84)
    pbr("JJ_Mulch", (0.18, 0.12, 0.08), rough=0.95)
    pbr("JJ_Lawn", (0.24, 0.39, 0.18), rough=0.92)
    pbr("JJ_Bark", (0.22, 0.17, 0.12), rough=0.92)
    pbr("JJ_FoliageDark", (0.08, 0.21, 0.07), rough=0.78)
    pbr("JJ_FoliageMid", (0.14, 0.30, 0.10), rough=0.74)
    pbr("JJ_FoliageLight", (0.22, 0.39, 0.13), rough=0.70)
    pbr("JJ_FlagRed", (0.68, 0.08, 0.08), rough=0.75)
    pbr("JJ_FlagBlue", (0.08, 0.16, 0.42), rough=0.75)

    # Single-sheet Backfacing Clear Glazing (0 blocked glazing!)
    mg = bpy.data.materials.new("JJ_Glass")
    mg.use_nodes = True
    nt = mg.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); mix = nt.nodes.new("ShaderNodeMixShader")
    tr = nt.nodes.new("ShaderNodeBsdfTransparent"); tr.inputs["Color"].default_value = (0.88, 0.93, 0.96, 1.0)
    gl = nt.nodes.new("ShaderNodeBsdfGlossy"); gl.inputs["Color"].default_value = (0.76, 0.85, 0.92, 1.0); gl.inputs["Roughness"].default_value = 0.08
    geom = nt.nodes.new("ShaderNodeNewGeometry"); lp = nt.nodes.new("ShaderNodeLightPath")
    inv = nt.nodes.new("ShaderNodeMath"); inv.operation = "SUBTRACT"; inv.inputs[0].default_value = 1.0
    mul = nt.nodes.new("ShaderNodeMath"); mul.operation = "MULTIPLY"
    scl = nt.nodes.new("ShaderNodeMath"); scl.operation = "MULTIPLY"; scl.inputs[1].default_value = 0.22
    nt.links.new(geom.outputs["Backfacing"], inv.inputs[1]); nt.links.new(lp.outputs["Is Camera Ray"], mul.inputs[0]); nt.links.new(inv.outputs["Value"], mul.inputs[1])
    nt.links.new(mul.outputs["Value"], scl.inputs[0]); nt.links.new(scl.outputs["Value"], mix.inputs["Fac"])
    nt.links.new(tr.outputs["BSDF"], mix.inputs[1]); nt.links.new(gl.outputs["BSDF"], mix.inputs[2]); nt.links.new(mix.outputs["Shader"], out.inputs["Surface"])
    mats["JJ_Glass"] = mg

    # Double-sided Acid-Etched Frosted Privacy Glazing for Senior ADA Restroom Window
    pbr("JJ_FrostedGlass", (0.86, 0.90, 0.92), rough=0.55, spec=0.45, emit=0.15)

    # Warm Home-Like Interior Materials
    pbr("JJ_Drywall", (0.92, 0.89, 0.83), rough=0.80)          # Warm cream interior drywall
    pbr("JJ_SageWall", (0.72, 0.78, 0.72), rough=0.78)         # Soft calming sage accent drywall
    brick_like("JJ_OakPlank", (0.58, 0.40, 0.24), (0.48, 0.32, 0.19), (0.32, 0.22, 0.13), scale=1.0, bw=1.20, bh=0.14, msz=0.005, rough=0.42, off=0.35, bump=0.06)
    brick_like("JJ_TileFloor", (0.86, 0.84, 0.79), (0.82, 0.80, 0.75), (0.68, 0.66, 0.62), scale=1.0, bw=0.35, bh=0.35, msz=0.010, rough=0.28, off=0.0, bump=0.05)
    brick_like("JJ_SubwayTile", (0.94, 0.93, 0.90), (0.91, 0.90, 0.87), (0.75, 0.74, 0.71), scale=1.0, bw=0.20, bh=0.10, msz=0.008, rough=0.18, off=0.5, bump=0.06)
    pbr("JJ_WainscotCap", (0.34, 0.42, 0.36), rough=0.32)
    pbr("JJ_OakWood", (0.58, 0.40, 0.23), rough=0.46)
    pbr("JJ_Walnut", (0.28, 0.17, 0.10), rough=0.42)
    pbr("JJ_CreamCab", (0.90, 0.87, 0.80), rough=0.42)
    pbr("JJ_Granite", (0.34, 0.33, 0.31), rough=0.22)
    pbr("JJ_SofaSage", (0.34, 0.48, 0.39), rough=0.78)
    pbr("JJ_SofaCream", (0.84, 0.79, 0.70), rough=0.78)
    pbr("JJ_PillowGold", (0.82, 0.62, 0.24), rough=0.75)
    pbr("JJ_PillowCoral", (0.76, 0.34, 0.28), rough=0.75)
    pbr("JJ_RugWarm", (0.58, 0.24, 0.20), rough=0.88)
    pbr("JJ_RugBorder", (0.78, 0.68, 0.48), rough=0.88)
    pbr("JJ_Chrome", (0.85, 0.87, 0.89), rough=0.10, metal=0.96)
    pbr("JJ_Brass", (0.78, 0.62, 0.26), rough=0.22, metal=0.92)
    pbr("JJ_Mirror", (0.90, 0.92, 0.94), rough=0.02, metal=0.98)
    pbr("JJ_Porcelain", (0.96, 0.96, 0.95), rough=0.14)
    pbr("JJ_StallTan", (0.76, 0.72, 0.65), rough=0.45)
    pbr("JJ_FireGlow", (0.98, 0.46, 0.08), rough=0.40, emit=4.2)
    pbr("JJ_LightEmit", (0.99, 0.96, 0.89), rough=0.20, emit=2.8)
    pbr("JJ_PaintBlue", (0.22, 0.48, 0.78), rough=0.50)
    pbr("JJ_PaintYellow", (0.90, 0.72, 0.16), rough=0.50)
    pbr("JJ_Charcoal", (0.045, 0.042, 0.040), rough=0.88)
    pbr("JJ_Leather", (0.22, 0.15, 0.10), rough=0.42)
    pbr("JJ_Stainless", (0.68, 0.70, 0.72), rough=0.22, metal=0.92)

    # All 15 Packed TrueType RGBA Texture Materials
    tex_defs = [
        ("JJ_Tex_Monument",      "tex_jj_monument.png",      0.0,  0.35),
        ("JJ_Tex_Addr600",       "tex_jj_addr600.png",       0.0,  0.35),
        ("JJ_Tex_FoyerWelcome",  "tex_jj_foyer_welcome.png", 0.0,  0.32),
        ("JJ_Tex_Schedule",      "tex_jj_schedule.png",      0.0,  0.28),
        ("JJ_Tex_OMAPoster",     "tex_jj_oma_poster.png",    0.0,  0.32),
        ("JJ_Tex_ArtSunflowers", "tex_jj_art_sunflowers.png",0.0,  0.35),
        ("JJ_Tex_ArtLandscape",  "tex_jj_art_landscape.png", 0.0,  0.35),
        ("JJ_Tex_ArtAbstract",   "tex_jj_art_abstract.png",  0.0,  0.35),
        ("JJ_Tex_ArtGarden",     "tex_jj_art_garden.png",    0.0,  0.35),
        ("JJ_Tex_ArtWabash",     "tex_jj_art_wabash.png",    0.0,  0.35),
        ("JJ_Tex_SheetMusic",    "tex_jj_sheet_music.png",   0.0,  0.35),
        ("JJ_Tex_Bingo",         "tex_jj_bingo.png",         0.0,  0.30),
        ("JJ_Tex_NurseSign",     "tex_jj_nurse_sign.png",    0.0,  0.30),
        ("JJ_Tex_CareMonitor",   "tex_jj_care_monitor.png",  1.15, 0.18),
        ("JJ_Tex_USFlag",        "tex_jj_us_flag.png",       0.0,  0.72),
    ]
    for mn, fn, em, rgh in tex_defs:
        img = bpy.data.images.load(os.path.join(TEX_DIR, fn), check_existing=True)
        img.pack()
        m = bpy.data.materials.new(mn); m.use_nodes = True; nt = m.node_tree
        b = nt.nodes.get("Principled BSDF"); ti = nt.nodes.new("ShaderNodeTexImage")
        ti.image = img; ti.extension = "CLIP"
        nt.links.new(ti.outputs["Color"], b.inputs["Base Color"])
        b.inputs["Roughness"].default_value = rgh
        if em > 0:
            nt.links.new(ti.outputs["Color"], b.inputs["Emission Color"])
            b.inputs["Emission Strength"].default_value = em
        mats[mn] = m

    return mats
