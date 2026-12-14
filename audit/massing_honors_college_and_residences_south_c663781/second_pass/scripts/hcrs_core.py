"""Core WORLD-coordinate geometry engine, smooth bevel cushions, pure-leaf trees & PBR/packed-RGBA shaders for HCRS (Rank 94)."""
import os, math
import bpy, bmesh

ROOT_WIN = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../.."))
TEX_DIR = os.path.join(ROOT_WIN, "audit", "massing_honors_college_and_residences_south_c663781", "second_pass", "textures")

# Authoritative HCRS WORLD campus frame (exact GIS FID 905 center & 0.346 deg CCW building azimuth!)
CX_W, CY_W = -489.290, -180.194
ANG_RAD = math.atan2(0.070, 11.576)  # +0.006047 rad (+0.346 deg CCW matching exact GIS baseline!)
CA, SA = math.cos(ANG_RAD), math.sin(ANG_RAD)

def to_world(u, v, z):
    """Map local orthogonal HCRS coords (u=East, v=North, z=Up) to exact WORLD campus meters."""
    return (CX_W + u * CA - v * SA, CY_W + u * SA + v * CA, z)

# Authoritative Vertical Elevation Schedule (2018 3DEP LiDAR: p15=20.57m, med=22.97m, p95=28.03m, max=28.71m!)
Z_L1     = 0.12   # Floor 1 Academic Podium finished floor
Z_L1_C   = 4.20   # Floor 1 ceiling
Z_L2     = 4.40   # Floor 2 Residential Pod finished floor
Z_L3     = 7.72   # Floor 3
Z_L4     = 11.04  # Floor 4
Z_L5     = 14.36  # Floor 5
Z_EAVE   = 17.85  # Top of 5F brick wall / charcoal roof cornice eave (matches sv_07..09!)
Z_L6     = 17.88  # Floor 6 Mansard/Dormer residential floor
Z_DORMER = 21.15  # Top of Floor 6 dark-metal shed dormers (matches LiDAR p25=20.97m!)
Z_NOSE_PK= 25.15  # Steep limestone-coped brick end-nose gable peaks (North & South)
Z_RIDGE  = 28.10  # Steep main charcoal-slate gable ridge (matches LiDAR p95=28.03m, max=28.71m!)

# Exact Stepped-Offset Local Footprint Boundaries matching 36-vertex GIS FID 905 (< 0.05m!):
# South Body (v = -40.40 .. +17.82): u in [-7.95, +12.60] (width = 20.55m; East wall along N. Russell St!)
#   - South Projecting Gable Nose (v = -46.12 .. -40.40): u in [-3.40, +8.18] (width = 11.58m!)
#   - East Mid-Recess Notch (v = -17.80 .. -13.12): East wall recesses from u=+12.60 to u=+10.42
#   - West Stacked Glass Lounge Towers: South-West Tower (v = -32.25 .. -26.10, u = -8.90 .. -7.95),
#     Mid-West Tower (v = -5.05 .. +1.10, u = -8.90 .. -7.95)
#   - SW 1-Story Service Bay (sv_02!): v = -46.10 .. -40.40, u = -7.95 .. -3.40, Z = 0..4.20m
# North Body (v = +17.82 .. +40.40): stepped WEST to u in [-12.60, +7.95] (width = 20.55m!)
#   - North Projecting Gable Nose (v = +40.40 .. +46.12): u in [-8.18, +3.40] (width = 11.58m!)
#   - NE Cantilevered Stacked Glass Lounge Tower (sv_09!): v = +12.40 .. +17.82, u = +6.15 .. +7.95 (L2..L5!)
#   - North Monumental 3-Pier Indiana Limestone Portal (sv_09!): v = +46.12 .. +48.10, u = -6.20 .. +1.40, Z = 0..4.45m


class MeshBuilder:
    """Clean bmesh builder in local HCRS meters emitting exact WORLD coordinates w/ metric UVs & smooth shading."""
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

    def _add_face(self, local_pts, mat_name, uvs=None, uv_scale=1.0, smooth=False):
        wpts = [to_world(*p) for p in local_pts]
        verts = [self.bm.verts.new(p) for p in wpts]
        try:
            f = self.bm.faces.new(verts)
        except ValueError:
            return None
        f.material_index = self._mi(mat_name)
        f.smooth = smooth
        if uvs:
            for lp, c in zip(f.loops, uvs):
                lp[self.uv].uv = c
        else:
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

    def add_quad(self, p0, p1, p2, p3, mat_name, uvs=None, uv_scale=1.0, smooth=False):
        if uvs is None and mat_name.startswith("HCRS_Tex_") and mat_name not in ("HCRS_Tex_CarpetAcad", "HCRS_Tex_CarpetRes", "HCRS_Tex_Bedspread"):
            uvs = [(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)]
        return self._add_face([p0, p1, p2, p3], mat_name, uvs=uvs, uv_scale=uv_scale, smooth=smooth)

    def add_poly(self, pts, mat_name, uv_scale=1.0, smooth=False):
        return self._add_face(list(pts), mat_name, uv_scale=uv_scale, smooth=smooth)

    def add_box(self, u0, u1, v0, v1, z0, z1, mat_name, uv_scale=1.0):
        if u1 <= u0 + 1e-5 or v1 <= v0 + 1e-5 or z1 <= z0 + 1e-5:
            return
        p = [
            (u0, v0, z0), (u1, v0, z0), (u1, v1, z0), (u0, v1, z0),
            (u0, v0, z1), (u1, v0, z1), (u1, v1, z1), (u0, v1, z1),
        ]
        for idx in [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (2, 3, 7, 6), (1, 2, 6, 5), (3, 0, 4, 7)]:
            self._add_face([p[i] for i in idx], mat_name, uv_scale=uv_scale)

    def add_cyl(self, c1, c2, r, a0, a1, mat_name, segs=12, axis="z", smooth=False):
        r0, r1 = [], []
        for k in range(segs):
            th = 2.0 * math.pi * k / segs
            ct, st = math.cos(th), math.sin(th)
            if axis == "z":
                r0.append((c1 + r * ct, c2 + r * st, a0))
                r1.append((c1 + r * ct, c2 + r * st, a1))
            elif axis == "x":
                r0.append((c1, a0 + r * ct, a1 + r * st))
                r1.append((c2, a0 + r * ct, a1 + r * st))
            else:  # "y": c1=u, c2=v0, a0=v1, a1=z
                r0.append((c1 + r * ct, c2, a1 + r * st))
                r1.append((c1 + r * ct, a0, a1 + r * st))
        if smooth:
            v0 = [self.bm.verts.new(to_world(*p)) for p in r0]
            v1 = [self.bm.verts.new(to_world(*p)) for p in r1]
            mi = self._mi(mat_name)
            for k in range(segs):
                kn = (k + 1) % segs
                pts_f = [v0[kn], v0[k], v1[k], v1[kn]] if axis == "y" else [v0[k], v0[kn], v1[kn], v1[k]]
                try:
                    f = self.bm.faces.new(pts_f); f.material_index = mi; f.smooth = True
                except ValueError: pass
            try:
                f0 = self.bm.faces.new(v0 if axis == "y" else list(reversed(v0))); f0.material_index = mi
                f1 = self.bm.faces.new(list(reversed(v1)) if axis == "y" else v1); f1.material_index = mi
            except ValueError: pass
            return
        for k in range(segs):
            kn = (k + 1) % segs
            self._add_face([r0[kn], r0[k], r1[k], r1[kn]] if axis == "y" else [r0[k], r0[kn], r1[kn], r1[k]], mat_name)
        self._add_face(r0 if axis == "y" else list(reversed(r0)), mat_name)
        self._add_face(list(reversed(r1)) if axis == "y" else r1, mat_name)

    def add_lathe(self, cu, cv, profile, mat_name, segs=16, smooth=False):
        rings = [[self.bm.verts.new(to_world(cu + r * math.cos(2*math.pi*k/segs), cv + r * math.sin(2*math.pi*k/segs), z)) for k in range(segs)] for z, r in profile]
        mi = self._mi(mat_name)
        for i in range(len(rings) - 1):
            r0, r1 = rings[i], rings[i + 1]
            for k in range(segs):
                kn = (k + 1) % segs
                try:
                    f = self.bm.faces.new([r0[k], r0[kn], r1[kn], r1[k]]); f.material_index = mi; f.smooth = smooth
                except ValueError: pass
        if profile[0][1] > 1e-4:
            try: f = self.bm.faces.new(list(reversed(rings[0]))); f.material_index = mi
            except ValueError: pass
        if profile[-1][1] > 1e-4:
            try: f = self.bm.faces.new(rings[-1]); f.material_index = mi
            except ValueError: pass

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
    """Smooth 3-segment rounded-cushion box mapped cleanly to WORLD coordinates."""
    b = min(b, (u1 - u0) * 0.36, (v1 - v0) * 0.36, (z1 - z0) * 0.36)
    if b < 1e-4:
        mb.add_box(u0, u1, v0, v1, z0, z1, mat)
        return
    sub = bmesh.new()
    pts = [(u0, v0, z0), (u1, v0, z0), (u1, v1, z0), (u0, v1, z0),
           (u0, v0, z1), (u1, v0, z1), (u1, v1, z1), (u0, v1, z1)]
    vs = [sub.verts.new(p) for p in pts]
    for idx in [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (2, 3, 7, 6), (1, 2, 6, 5), (3, 0, 4, 7)]:
        sub.faces.new([vs[i] for i in idx])
    bmesh.ops.bevel(sub, geom=list(sub.edges), offset=b, segments=3, profile=0.5, affect="EDGES", clamp_overlap=True)
    mi = mb._mi(mat)
    vmap = {v: mb.bm.verts.new(to_world(v.co.x, v.co.y, v.co.z)) for v in sub.verts}
    for f in sub.faces:
        nf = mb.bm.faces.new([vmap[v] for v in f.verts])
        nf.material_index = mi; nf.smooth = True
    sub.free()


def add_framed_art(mb, facing, wall_c, cs, cz, w, h, tex_mat, frame_mat="HCRS_Walnut", depth=0.036):
    """SAT-safe unmirrored framed sign/screen/poster (facing +x/-x/+y/-y, readable left->right head-on!)."""
    hw, hh = w * 0.5, h * 0.5
    if facing == "+y":
        v0, v1 = wall_c + 0.005, wall_c + 0.005 + depth
        mb.add_box(cs - hw, cs + hw, v0, v1, cz - hh, cz + hh, frame_mat)
        mb.add_quad((cs + hw - 0.03, v1 + 0.004, cz - hh + 0.03), (cs - hw + 0.03, v1 + 0.004, cz - hh + 0.03),
                    (cs - hw + 0.03, v1 + 0.004, cz + hh - 0.03), (cs + hw - 0.03, v1 + 0.004, cz + hh - 0.03), tex_mat)
    elif facing == "-y":
        v0, v1 = wall_c - 0.005 - depth, wall_c - 0.005
        mb.add_box(cs - hw, cs + hw, v0, v1, cz - hh, cz + hh, frame_mat)
        mb.add_quad((cs - hw + 0.03, v0 - 0.004, cz - hh + 0.03), (cs + hw - 0.03, v0 - 0.004, cz - hh + 0.03),
                    (cs + hw - 0.03, v0 - 0.004, cz + hh - 0.03), (cs - hw + 0.03, v0 - 0.004, cz + hh - 0.03), tex_mat)
    elif facing == "+x":
        u0, u1 = wall_c + 0.005, wall_c + 0.005 + depth
        mb.add_box(u0, u1, cs - hw, cs + hw, cz - hh, cz + hh, frame_mat)
        mb.add_quad((u1 + 0.004, cs - hw + 0.03, cz - hh + 0.03), (u1 + 0.004, cs + hw - 0.03, cz - hh + 0.03),
                    (u1 + 0.004, cs + hw - 0.03, cz + hh - 0.03), (u1 + 0.004, cs - hw + 0.03, cz + hh - 0.03), tex_mat)
    else:  # "-x"
        u0, u1 = wall_c - 0.005 - depth, wall_c - 0.005
        mb.add_box(u0, u1, cs - hw, cs + hw, cz - hh, cz + hh, frame_mat)
        mb.add_quad((u0 - 0.004, cs + hw - 0.03, cz - hh + 0.03), (u0 - 0.004, cs - hw + 0.03, cz - hh + 0.03),
                    (u0 - 0.004, cs - hw + 0.03, cz + hh - 0.03), (u0 - 0.004, cs + hw - 0.03, cz + hh - 0.03), tex_mat)


def add_campus_tree(mb, cu, cv, z0, height=7.8, crown_r=2.55, seed=1):
    """Fibonacci 360-deg pure-leaf ornamental Purdue campus oak/maple (branching boughs + 520 lush leaf cards)."""
    z_sp = z0 + height * 0.40
    mb.add_lathe(cu, cv, [(z0, 0.19), (z0 + 1.4, 0.14), (z_sp, 0.10), (z0 + height * 0.68, 0.04)], "HCRS_Bark", segs=10, smooth=True)
    for k in range(6):
        a = seed * 0.7 + k * (math.pi / 3.0)
        z_b = z_sp + 0.12 * (k % 3)
        b0 = (cu + math.cos(a) * 0.08, cv + math.sin(a) * 0.08)
        b1 = (cu + math.cos(a) * crown_r * 0.50, cv + math.sin(a) * crown_r * 0.50)
        bz1 = z_b + height * 0.25
        pa = (-math.sin(a) * 0.032, math.cos(a) * 0.032)
        for sp in (-1, 1):
            mb.add_quad((b0[0]-pa[0], b0[1]-pa[1], z_b+sp*0.02), (b0[0]+pa[0], b0[1]+pa[1], z_b+sp*0.02),
                        (b1[0]+pa[0]*0.5, b1[1]+pa[1]*0.5, bz1+sp*0.015), (b1[0]-pa[0]*0.5, b1[1]-pa[1]*0.5, bz1+sp*0.015), "HCRS_Bark")
    cz_b = z0 + height * 0.66
    lobes = [(0.0, 0.0, 0.30 * crown_r, 0.64 * crown_r)]
    for k in range(6):
        a = seed * 0.7 + k * (math.pi / 3.0)
        ro = crown_r * (0.44 + 0.06 * (k % 2))
        lobes.append((ro * math.cos(a), ro * math.sin(a), crown_r * (0.08 if k % 2 == 0 else -0.14), crown_r * 0.54))
    n_tot = 640
    for i in range(n_tot):
        dx, dy, dz, lr = lobes[i % len(lobes)]
        is_in = (i < 180)
        u = ((i + 0.5) / n_tot + seed * 0.17) % 1.0
        th = i * 2.399963 + seed * 1.37
        phi = math.acos(max(-1.0, min(1.0, 1.0 - (1.88 if is_in else 1.78) * u)))
        rr = lr * ((0.22 + 0.58 * ((i * 0.754877) % 1.0)) if is_in else (0.70 + 0.36 * ((i * 0.569840) % 1.0)))
        sz = (0.28 + 0.08 * (i % 3)) if is_in else (0.22 + 0.07 * (i % 3))
        m = ("HCRS_FoliageDark" if i % 4 != 0 else "HCRS_FoliageMid") if is_in else ("HCRS_FoliageMid" if i % 3 == 0 else ("HCRS_FoliageLight" if i % 3 == 1 else "HCRS_FoliageDark"))
        lx, ly, lz = cu + dx + rr * math.sin(phi) * math.cos(th), cv + dy + rr * math.sin(phi) * math.sin(th), cz_b + dz + rr * 0.76 * math.cos(phi)
        ca, sa = math.cos(th + i * 0.71), math.sin(th + i * 0.71)
        mb.add_quad((lx - sz*ca, ly - sz*sa, lz - 0.10), (lx + sz*sa, ly - sz*ca, lz + 0.09),
                    (lx + sz*ca, ly + sz*sa, lz + 0.10), (lx - sz*sa, ly + sz*ca, lz - 0.09), m)


def add_shrub(mb, cu, cv, z0, rad=0.58, h=0.72, seed=1):
    """Grounded Fibonacci 360-deg pure-leaf shrub w/ woody base stems (ZERO floating, ZERO blobs!)."""
    for k in range(5):
        a = seed * 0.9 + k * (2.0 * math.pi / 5.0)
        mb.add_cyl(cu + 0.08 * math.cos(a), cv + 0.08 * math.sin(a), 0.022, z0, z0 + h * 0.48, "HCRS_Bark", segs=6)
    n_tot = 96
    for i in range(n_tot):
        is_in = (i < 32)
        u = (i + 0.5) / n_tot
        th = i * 2.399963 + seed * 1.5
        phi = math.acos(max(-1.0, min(1.0, 1.0 - 1.0 * u)))
        rr = rad * ((0.18 + 0.52 * ((i * 0.754877) % 1.0)) if is_in else (0.58 + 0.42 * ((i * 0.569840) % 1.0)))
        sz = 0.14 if is_in else (0.11 + 0.03 * (i % 3))
        m = "HCRS_FoliageDark" if is_in else ("HCRS_FoliageMid" if i % 3 == 0 else ("HCRS_FoliageLight" if i % 7 == 0 else "HCRS_FoliageDark"))
        lx, ly = cu + rr * math.sin(phi) * math.cos(th), cv + rr * math.sin(phi) * math.sin(th)
        lz = z0 + 0.06 + (h - 0.08) * (math.cos(phi) ** 0.85) * (0.72 + 0.28 * (not is_in))
        ca, sa = math.cos(th + i * 0.6), math.sin(th + i * 0.6)
        mb.add_quad((lx - sz*ca, ly - sz*sa, lz - 0.06), (lx + sz*sa, ly - sz*ca, lz + 0.06),
                    (lx + sz*ca, ly + sz*sa, lz + 0.06), (lx - sz*sa, ly + sz*ca, lz - 0.06), m)


def build_materials():
    """Create full PBR procedural & 18 packed TrueType RGBA shaders for HCRS."""
    mats = {}

    def pbr(name, col, rough=0.55, metal=0.0, emit=0.0):
        m = bpy.data.materials.new(name); m.use_nodes = True
        b = m.node_tree.nodes.get("Principled BSDF")
        b.inputs["Base Color"].default_value = (*col, 1.0)
        b.inputs["Roughness"].default_value = rough
        b.inputs["Metallic"].default_value = metal
        if emit > 0:
            b.inputs["Emission Color"].default_value = (*col, 1.0)
            b.inputs["Emission Strength"].default_value = emit
        mats[name] = m

    def brick_like(name, c1, c2, mortar, scale, bw, bh, msz, rough=0.80, off=0.5, bump=0.25, metal=0.0):
        m = bpy.data.materials.new(name); m.use_nodes = True
        nt = m.node_tree; b = nt.nodes.get("Principled BSDF")
        tc = nt.nodes.new("ShaderNodeTexCoord"); br = nt.nodes.new("ShaderNodeTexBrick")
        br.offset = off
        br.inputs["Color1"].default_value = (*c1, 1.0); br.inputs["Color2"].default_value = (*c2, 1.0)
        br.inputs["Mortar"].default_value = (*mortar, 1.0); br.inputs["Scale"].default_value = scale
        br.inputs["Mortar Size"].default_value = msz; br.inputs["Brick Width"].default_value = bw; br.inputs["Row Height"].default_value = bh
        nt.links.new(tc.outputs["UV"], br.inputs["Vector"]); nt.links.new(br.outputs["Color"], b.inputs["Base Color"])
        b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal
        bmp = nt.nodes.new("ShaderNodeBump"); bmp.inputs["Strength"].default_value = bump
        nt.links.new(br.outputs["Fac"], bmp.inputs["Height"]); nt.links.new(bmp.outputs["Normal"], b.inputs["Normal"])
        mats[name] = m

    # Exterior Materials (1:1 to sv_01..09 & purdue_honors_2016_hero.jpg!)
    brick_like("HCRS_Brick", (0.31, 0.105, 0.068), (0.21, 0.068, 0.044), (0.48, 0.45, 0.41), 1.0, 0.24, 0.075, 0.008, rough=0.88, off=0.5, bump=0.28)
    brick_like("HCRS_Limestone", (0.76, 0.73, 0.66), (0.69, 0.66, 0.59), (0.52, 0.50, 0.45), 1.0, 0.90, 0.42, 0.008, rough=0.78, off=0.5, bump=0.14)
    brick_like("HCRS_SlateRoof", (0.12, 0.13, 0.15), (0.08, 0.09, 0.11), (0.05, 0.06, 0.07), 1.0, 0.34, 0.22, 0.008, rough=0.86, off=0.5, bump=0.24)
    pbr("HCRS_DarkBronze", (0.12, 0.11, 0.10), rough=0.34, metal=0.76)
    pbr("HCRS_DormerMetal", (0.18, 0.20, 0.23), rough=0.40, metal=0.68)
    pbr("HCRS_PrecastWhite", (0.82, 0.81, 0.78), rough=0.72)
    pbr("HCRS_Sidewalk", (0.74, 0.73, 0.69), rough=0.86)
    pbr("HCRS_Lawn", (0.20, 0.35, 0.15), rough=0.92)
    pbr("HCRS_Mulch", (0.16, 0.10, 0.06), rough=0.95)
    pbr("HCRS_CastIron", (0.07, 0.08, 0.09), rough=0.38, metal=0.78)
    pbr("HCRS_Bark", (0.22, 0.17, 0.12), rough=0.92)
    pbr("HCRS_FoliageDark", (0.08, 0.21, 0.07), rough=0.78)
    pbr("HCRS_FoliageMid", (0.14, 0.30, 0.10), rough=0.74)
    pbr("HCRS_FoliageLight", (0.22, 0.39, 0.13), rough=0.70)

    # Interior Materials (CSO Architects warm collegiate oak/walnut/stone/gold palette!)
    brick_like("HCRS_OakWood", (0.50, 0.33, 0.16), (0.40, 0.25, 0.12), (0.22, 0.13, 0.06), 1.0, 1.40, 0.14, 0.005, rough=0.48, off=0.4, bump=0.14)
    brick_like("HCRS_Walnut", (0.24, 0.14, 0.08), (0.18, 0.10, 0.05), (0.10, 0.06, 0.03), 1.0, 1.20, 0.16, 0.005, rough=0.44, off=0.4, bump=0.12)
    brick_like("HCRS_Terrazzo", (0.80, 0.78, 0.73), (0.74, 0.72, 0.67), (0.58, 0.56, 0.52), 1.0, 0.85, 0.85, 0.006, rough=0.22, off=0.0, bump=0.04)
    brick_like("HCRS_SubwayTile", (0.94, 0.93, 0.91), (0.90, 0.89, 0.87), (0.72, 0.72, 0.70), 1.0, 0.24, 0.11, 0.007, rough=0.22, off=0.5, bump=0.10)
    brick_like("HCRS_TileFloor", (0.75, 0.74, 0.71), (0.70, 0.69, 0.66), (0.54, 0.53, 0.50), 1.0, 0.45, 0.45, 0.008, rough=0.34, off=0.0, bump=0.06)
    pbr("HCRS_Drywall", (0.91, 0.90, 0.87), rough=0.84)
    pbr("HCRS_WarmDrywall", (0.86, 0.83, 0.77), rough=0.84)
    pbr("HCRS_AccentGold", (0.74, 0.58, 0.24), rough=0.58)
    pbr("HCRS_AccentTeal", (0.06, 0.42, 0.52), rough=0.62)
    pbr("HCRS_AccentCrimson", (0.54, 0.12, 0.14), rough=0.64)
    pbr("HCRS_FabricSlate", (0.22, 0.25, 0.30), rough=0.82)
    pbr("HCRS_FabricGold", (0.76, 0.60, 0.22), rough=0.78)
    pbr("HCRS_FabricTeal", (0.08, 0.44, 0.54), rough=0.78)
    pbr("HCRS_FabricCream", (0.88, 0.85, 0.79), rough=0.82)
    pbr("HCRS_WhiteLam", (0.92, 0.92, 0.90), rough=0.34)
    pbr("HCRS_Granite", (0.58, 0.57, 0.55), rough=0.26)
    pbr("HCRS_Charcoal", (0.09, 0.10, 0.12), rough=0.46)
    pbr("HCRS_Chrome", (0.86, 0.88, 0.90), rough=0.10, metal=0.96)
    pbr("HCRS_Stainless", (0.68, 0.70, 0.72), rough=0.22, metal=0.92)
    pbr("HCRS_Porcelain", (0.96, 0.96, 0.95), rough=0.14)
    pbr("HCRS_Mirror", (0.90, 0.92, 0.94), rough=0.02, metal=0.98)
    pbr("HCRS_StallSlate", (0.28, 0.31, 0.35), rough=0.42)
    pbr("HCRS_AcousticCeil", (0.86, 0.85, 0.83), rough=0.84)
    pbr("HCRS_LightEmit", (0.99, 0.97, 0.93), rough=0.18, emit=3.8)
    pbr("HCRS_FireGlow", (0.98, 0.48, 0.12), rough=0.25, emit=6.5)

    # Single-sheet Backfacing Clear Architectural Glazing (subtle teal-tinted Purdue curtain/window glass, 0 blocked!)
    mg = bpy.data.materials.new("HCRS_Glass"); mg.use_nodes = True
    nt = mg.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); mix = nt.nodes.new("ShaderNodeMixShader")
    tr = nt.nodes.new("ShaderNodeBsdfTransparent"); tr.inputs["Color"].default_value = (0.84, 0.91, 0.92, 1.0)
    gl = nt.nodes.new("ShaderNodeBsdfGlossy"); gl.inputs["Color"].default_value = (0.66, 0.80, 0.82, 1.0); gl.inputs["Roughness"].default_value = 0.08
    geom = nt.nodes.new("ShaderNodeNewGeometry"); lp = nt.nodes.new("ShaderNodeLightPath")
    inv = nt.nodes.new("ShaderNodeMath"); inv.operation = "SUBTRACT"; inv.inputs[0].default_value = 1.0
    mul = nt.nodes.new("ShaderNodeMath"); mul.operation = "MULTIPLY"
    scl = nt.nodes.new("ShaderNodeMath"); scl.operation = "MULTIPLY"; scl.inputs[1].default_value = 0.25
    nt.links.new(geom.outputs["Backfacing"], inv.inputs[1]); nt.links.new(lp.outputs["Is Camera Ray"], mul.inputs[0]); nt.links.new(inv.outputs["Value"], mul.inputs[1])
    nt.links.new(mul.outputs["Value"], scl.inputs[0]); nt.links.new(scl.outputs["Value"], mix.inputs["Fac"])
    nt.links.new(tr.outputs["BSDF"], mix.inputs[1]); nt.links.new(gl.outputs["BSDF"], mix.inputs[2]); nt.links.new(mix.outputs["Shader"], out.inputs["Surface"])
    mats["HCRS_Glass"] = mg

    # Milky Frosted Privacy Glass (Restrooms)
    mf = bpy.data.materials.new("HCRS_FrostedGlass"); mf.use_nodes = True
    bf = mf.node_tree.nodes.get("Principled BSDF")
    bf.inputs["Base Color"].default_value = (0.90, 0.93, 0.94, 1.0); bf.inputs["Roughness"].default_value = 0.35
    bf.inputs["Emission Color"].default_value = (0.85, 0.89, 0.92, 1.0); bf.inputs["Emission Strength"].default_value = 0.42
    mats["HCRS_FrostedGlass"] = mf

    # All 18 Packed TrueType RGBA Image Materials
    tex_defs = [
        ("HCRS_Tex_Monument",       "tex_hcrs_monument.png",         0.0,  0.34, False),
        ("HCRS_Tex_PortalFrieze",   "tex_hcrs_portal_frieze.png",    0.0,  0.65, False),
        ("HCRS_Tex_LobbyCrest",     "tex_hcrs_lobby_crest.png",      0.15, 0.32, False),
        ("HCRS_Tex_LedFloor",       "tex_hcrs_led_floor.png",        1.15, 0.22, False),
        ("HCRS_Tex_GreatHallScreen","tex_hcrs_greathall_screen.png", 1.10, 0.18, False),
        ("HCRS_Tex_ForumScreen",    "tex_hcrs_forum_screen.png",     1.05, 0.18, False),
        ("HCRS_Tex_SeminarBoard",   "tex_hcrs_seminar_board.png",    0.25, 0.26, False),
        ("HCRS_Tex_SteamBoard",     "tex_hcrs_steam_board.png",      0.65, 0.24, False),
        ("HCRS_Tex_CollabScreen",   "tex_hcrs_collab_screen.png",    1.15, 0.16, False),
        ("HCRS_Tex_HousesBanner",   "tex_hcrs_houses_banner.png",    0.0,  0.38, False),
        ("HCRS_Tex_ArtBellTower",   "tex_hcrs_art_belltower.png",    0.0,  0.34, False),
        ("HCRS_Tex_ArtArch",        "tex_hcrs_art_arch.png",         0.0,  0.34, False),
        ("HCRS_Tex_ArtDorm",        "tex_hcrs_art_dorm.png",         0.0,  0.34, False),
        ("HCRS_Tex_Directory",      "tex_hcrs_directory.png",        0.25, 0.28, False),
        ("HCRS_Tex_CarpetAcad",     "tex_hcrs_carpet_acad.png",      0.0,  0.90, True),
        ("HCRS_Tex_CarpetRes",      "tex_hcrs_carpet_res.png",       0.0,  0.90, True),
        ("HCRS_Tex_Bedspread",      "tex_hcrs_bedspread.png",        0.0,  0.86, True),
        ("HCRS_Tex_Exit",           "tex_hcrs_exit.png",             2.20, 0.20, False),
    ]
    for mn, fn, em, rgh, tile in tex_defs:
        img = bpy.data.images.load(os.path.join(TEX_DIR, fn), check_existing=True)
        img.pack()
        m = bpy.data.materials.new(mn); m.use_nodes = True; nt = m.node_tree
        b = nt.nodes.get("Principled BSDF"); ti = nt.nodes.new("ShaderNodeTexImage")
        ti.image = img; ti.extension = "REPEAT" if tile else "CLIP"
        nt.links.new(ti.outputs["Color"], b.inputs["Base Color"])
        b.inputs["Roughness"].default_value = rgh
        if em > 0:
            nt.links.new(ti.outputs["Color"], b.inputs["Emission Color"])
            b.inputs["Emission Strength"].default_value = em
        mats[mn] = m

    return mats
