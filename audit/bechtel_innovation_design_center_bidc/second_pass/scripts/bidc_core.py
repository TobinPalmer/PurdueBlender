"""Core local-frame geometry engine, smooth bevel cushions, pure-leaf trees & PBR/packed-RGBA shaders for BIDC (Rank 84)."""
import os, math
import bpy, bmesh

ROOT_WIN = r"C:\Users\Tobin\Documents\Blender\PurdueMap"
TEX_DIR = os.path.join(ROOT_WIN, "audit", "bechtel_innovation_design_center_bidc", "second_pass", "textures")

# Authoritative 24-vertex Purdue GIS FID 912 local coordinates (X=[-18.61,+17.64], Y=[-17.73,+15.81])
# Surveyed 2018 3DEP LiDAR heights (in2018_29951885_12_ndhm.tif):
Z_F1       = 0.10   # Floor 1 finished floor elevation
Z_CANOPY   = 4.35   # South 3rd St charcoal entry canopy top / 2F curtain wall sill
Z_F2       = 4.85   # Floor 2 finished floor elevation
Z_ROOF     = 9.75   # Main flat white TPO roof deck (LiDAR med=9.86m!)
Z_PARAPET  = 10.25  # Perimeter parapet coping top (LiDAR SW max=10.27m!)
Z_SKYLIGHT = 11.40  # Central angled atrium skylight monitor (LiDAR p90=11.41m!)
Z_NE_MECH  = 12.35  # NE rooftop screened AHU/exhaust stack (LiDAR max=12.51m!)

# Primary orthogonal shell boundaries matching GIS FID 912 (< 0.05m):
X_W_MAIN  = -18.04  # West Russell St silver ACM wall
X_W_NW    = -16.89  # NW red-brick high-bay wall
X_E       =  17.60  # East warm Purdue red-brick wall
Y_N       =  15.78  # North high-bay & receiving wall
Y_S_VEST  = -17.00  # SW Vestibule 1H02 South face
Y_S_E     = -16.44  # SE Brick Bay South face
Y_S_MID_W = -14.18  # South angled storefront West start (X=-12.58)
Y_S_MID_E = -15.75  # South angled storefront East end (X=+12.92)


class MeshBuilder:
    """Clean bmesh builder in local meters with unskewed metric UVs & smooth-shading option."""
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

    def _add_face(self, pts, mat_name, uvs=None, uv_scale=1.0, smooth=False):
        verts = [self.bm.verts.new(p) for p in pts]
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
            p0, p1, p2 = pts[0], pts[1], pts[2]
            e1 = (p1[0]-p0[0], p1[1]-p0[1], p1[2]-p0[2])
            e2 = (p2[0]-p0[0], p2[1]-p0[1], p2[2]-p0[2])
            nx = abs(e1[1]*e2[2] - e1[2]*e2[1])
            ny = abs(e1[2]*e2[0] - e1[0]*e2[2])
            nz = abs(e1[0]*e2[1] - e1[1]*e2[0])
            for lp, p in zip(f.loops, pts):
                if nz >= nx and nz >= ny:
                    lp[self.uv].uv = (p[0] * uv_scale, p[1] * uv_scale)
                elif nx >= ny:
                    lp[self.uv].uv = (p[1] * uv_scale, p[2] * uv_scale)
                else:
                    lp[self.uv].uv = (p[0] * uv_scale, p[2] * uv_scale)
        return f

    def add_quad(self, p0, p1, p2, p3, mat_name, uvs=None, uv_scale=1.0, smooth=False):
        if uvs is None and mat_name.startswith("BIDC_Tex_") and mat_name != "BIDC_Tex_Carpet":
            uvs = [(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)]
        return self._add_face([p0, p1, p2, p3], mat_name, uvs=uvs, uv_scale=uv_scale, smooth=smooth)

    def add_poly(self, pts, mat_name, uv_scale=1.0, smooth=False):
        return self._add_face(list(pts), mat_name, uv_scale=uv_scale, smooth=smooth)

    def add_box(self, x0, x1, y0, y1, z0, z1, mat_name, uv_scale=1.0):
        if x1 <= x0 + 1e-5 or y1 <= y0 + 1e-5 or z1 <= z0 + 1e-5:
            return
        p = [
            (x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0),
            (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1),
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
            else:  # "y": c1=x, c2=y0, a0=y1, a1=z
                r0.append((c1 + r * ct, c2, a1 + r * st))
                r1.append((c1 + r * ct, a0, a1 + r * st))
        if smooth:
            v0 = [self.bm.verts.new(p) for p in r0]
            v1 = [self.bm.verts.new(p) for p in r1]
            mi = self._mi(mat_name)
            for k in range(segs):
                kn = (k + 1) % segs
                pts_f = [v0[kn], v0[k], v1[k], v1[kn]] if axis == "y" else [v0[k], v0[kn], v1[kn], v1[k]]
                try:
                    f = self.bm.faces.new(pts_f); f.material_index = mi; f.smooth = True
                except ValueError: pass
            try:
                f0 = self.bm.faces.new(v0 if axis == "y" else list(reversed(v0))); f0.material_index = mi; f0.smooth = False
                f1 = self.bm.faces.new(list(reversed(v1)) if axis == "y" else v1); f1.material_index = mi; f1.smooth = False
            except ValueError: pass
            return
        for k in range(segs):
            kn = (k + 1) % segs
            if axis == "y":
                self._add_face([r0[kn], r0[k], r1[k], r1[kn]], mat_name)
            else:
                self._add_face([r0[k], r0[kn], r1[kn], r1[k]], mat_name)
        if axis == "y":
            self._add_face(r0, mat_name); self._add_face(list(reversed(r1)), mat_name)
        else:
            self._add_face(list(reversed(r0)), mat_name); self._add_face(r1, mat_name)

    def add_lathe(self, cx, cy, profile, mat_name, segs=16, smooth=False):
        rings = [[self.bm.verts.new((cx + r * math.cos(2*math.pi*k/segs), cy + r * math.sin(2*math.pi*k/segs), z)) for k in range(segs)] for z, r in profile]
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


def add_beveled_box(mb, x0, x1, y0, y1, z0, z1, b, mat):
    """Smooth 3-segment rounded-cushion box for modern modular sofas, lounge pods & chairs."""
    b = min(b, (x1 - x0) * 0.36, (y1 - y0) * 0.36, (z1 - z0) * 0.36)
    if b < 1e-4:
        mb.add_box(x0, x1, y0, y1, z0, z1, mat)
        return
    sub = bmesh.new()
    pts = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0),
           (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]
    vs = [sub.verts.new(p) for p in pts]
    for idx in [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (2, 3, 7, 6), (1, 2, 6, 5), (3, 0, 4, 7)]:
        sub.faces.new([vs[i] for i in idx])
    bmesh.ops.bevel(sub, geom=list(sub.edges), offset=b, segments=3, profile=0.5, affect="EDGES", clamp_overlap=True)
    mi = mb._mi(mat)
    vmap = {v: mb.bm.verts.new(v.co) for v in sub.verts}
    for f in sub.faces:
        nf = mb.bm.faces.new([vmap[v] for v in f.verts])
        nf.material_index = mi; nf.smooth = True
    sub.free()


def add_framed_art(mb, facing, wall_c, cs, cz, w, h, tex_mat, frame_mat="BIDC_Charcoal", depth=0.035):
    """SAT-safe unmirrored framed sign/screen/poster (facing +x/-x/+y/-y, readable left->right head-on!)."""
    hw, hh = w * 0.5, h * 0.5
    if facing == "+y":
        y0, y1 = wall_c + 0.005, wall_c + 0.005 + depth
        mb.add_box(cs - hw, cs + hw, y0, y1, cz - hh, cz + hh, frame_mat)
        mb.add_quad((cs + hw - 0.03, y1 + 0.004, cz - hh + 0.03), (cs - hw + 0.03, y1 + 0.004, cz - hh + 0.03),
                    (cs - hw + 0.03, y1 + 0.004, cz + hh - 0.03), (cs + hw - 0.03, y1 + 0.004, cz + hh - 0.03), tex_mat)
    elif facing == "-y":
        y0, y1 = wall_c - 0.005 - depth, wall_c - 0.005
        mb.add_box(cs - hw, cs + hw, y0, y1, cz - hh, cz + hh, frame_mat)
        mb.add_quad((cs - hw + 0.03, y0 - 0.004, cz - hh + 0.03), (cs + hw - 0.03, y0 - 0.004, cz - hh + 0.03),
                    (cs + hw - 0.03, y0 - 0.004, cz + hh - 0.03), (cs - hw + 0.03, y0 - 0.004, cz + hh - 0.03), tex_mat)
    elif facing == "+x":
        x0, x1 = wall_c + 0.005, wall_c + 0.005 + depth
        mb.add_box(x0, x1, cs - hw, cs + hw, cz - hh, cz + hh, frame_mat)
        mb.add_quad((x1 + 0.004, cs - hw + 0.03, cz - hh + 0.03), (x1 + 0.004, cs + hw - 0.03, cz - hh + 0.03),
                    (x1 + 0.004, cs + hw - 0.03, cz + hh - 0.03), (x1 + 0.004, cs - hw + 0.03, cz + hh - 0.03), tex_mat)
    else:  # "-x"
        x0, x1 = wall_c - 0.005 - depth, wall_c - 0.005
        mb.add_box(x0, x1, cs - hw, cs + hw, cz - hh, cz + hh, frame_mat)
        mb.add_quad((x0 - 0.004, cs + hw - 0.03, cz - hh + 0.03), (x0 - 0.004, cs - hw + 0.03, cz - hh + 0.03),
                    (x0 - 0.004, cs - hw + 0.03, cz + hh - 0.03), (x0 - 0.004, cs + hw - 0.03, cz + hh - 0.03), tex_mat)


def add_street_tree(mb, cx, cy, z0, height=5.8, crown_r=1.85, seed=1):
    """Fibonacci 360-deg pure-leaf ornamental urban street tree (branching boughs + 460 lush leaf cards — ZERO blobs!)."""
    z_sp = z0 + height * 0.42
    mb.add_lathe(cx, cy, [(z0, 0.14), (z0 + 1.2, 0.11), (z_sp, 0.08), (z0 + height * 0.68, 0.035)], "BIDC_Bark", segs=10, smooth=True)
    for k in range(6):
        a = seed * 0.6 + k * (math.pi / 3.0)
        z_b = z_sp + 0.08 * (k % 3)
        b0 = (cx + math.cos(a) * 0.07, cy + math.sin(a) * 0.07)
        b1 = (cx + math.cos(a) * crown_r * 0.48, cy + math.sin(a) * crown_r * 0.48)
        bz1 = z_b + height * 0.24
        pa = (-math.sin(a) * 0.028, math.cos(a) * 0.028)
        for sp in (-1, 1):
            mb.add_quad((b0[0]-pa[0], b0[1]-pa[1], z_b+sp*0.02), (b0[0]+pa[0], b0[1]+pa[1], z_b+sp*0.02),
                        (b1[0]+pa[0]*0.5, b1[1]+pa[1]*0.5, bz1+sp*0.015), (b1[0]-pa[0]*0.5, b1[1]-pa[1]*0.5, bz1+sp*0.015), "BIDC_Bark")
    cz_b = z0 + height * 0.68
    lobes = [(0.0, 0.0, 0.30 * crown_r, 0.55 * crown_r)]
    for k in range(6):
        a = seed * 0.6 + k * (math.pi / 3.0)
        ro = crown_r * (0.40 + 0.05 * (k % 2))
        lobes.append((ro * math.cos(a), ro * math.sin(a), crown_r * (0.08 if k % 2 == 0 else -0.12), crown_r * 0.46))
    n_tot = 460
    for i in range(n_tot):
        dx, dy, dz, lr = lobes[i % len(lobes)]
        is_in = (i < 160)
        u = ((i + 0.5) / n_tot + seed * 0.19) % 1.0
        th = i * 2.399963 + seed * 1.37
        phi = math.acos(max(-1.0, min(1.0, 1.0 - (1.88 if is_in else 1.78) * u)))
        rr = lr * ((0.22 + 0.58 * ((i * 0.754877) % 1.0)) if is_in else (0.70 + 0.36 * ((i * 0.569840) % 1.0)))
        sz = (0.24 + 0.07 * (i % 3)) if is_in else (0.19 + 0.06 * (i % 3))
        m = ("BIDC_FoliageDark" if i % 4 != 0 else "BIDC_FoliageMid") if is_in else ("BIDC_FoliageMid" if i % 3 == 0 else ("BIDC_FoliageLight" if i % 3 == 1 else "BIDC_FoliageDark"))
        lx, ly, lz = cx + dx + rr * math.sin(phi) * math.cos(th), cy + dy + rr * math.sin(phi) * math.sin(th), cz_b + dz + rr * 0.76 * math.cos(phi)
        ca, sa = math.cos(th + i * 0.71), math.sin(th + i * 0.71)
        mb.add_quad((lx - sz*ca, ly - sz*sa, lz - 0.09), (lx + sz*sa, ly - sz*ca, lz + 0.08),
                    (lx + sz*ca, ly + sz*sa, lz + 0.09), (lx - sz*sa, ly + sz*ca, lz - 0.08), m)


def add_shrub(mb, cx, cy, z0, rad=0.52, h=0.68, seed=1):
    """Grounded Fibonacci 360-deg pure-leaf ornamental shrub w/ woody base stems (ZERO floating, ZERO blobs!)."""
    # Woody base stems touching soil/mulch cleanly
    for k in range(5):
        a = seed * 0.9 + k * (2.0 * math.pi / 5.0)
        mb.add_cyl(cx + 0.08 * math.cos(a), cy + 0.08 * math.sin(a), 0.022, z0, z0 + h * 0.48, "BIDC_Bark", segs=6)
    n_tot = 96
    for i in range(n_tot):
        is_in = (i < 32)
        u = (i + 0.5) / n_tot
        th = i * 2.399963 + seed * 1.5
        phi = math.acos(max(-1.0, min(1.0, 1.0 - 1.0 * u)))
        rr = rad * ((0.18 + 0.52 * ((i * 0.754877) % 1.0)) if is_in else (0.58 + 0.42 * ((i * 0.569840) % 1.0)))
        sz = 0.14 if is_in else (0.11 + 0.03 * (i % 3))
        m = "BIDC_FoliageDark" if is_in else ("BIDC_FoliageMid" if i % 3 == 0 else ("BIDC_FoliageLight" if i % 7 == 0 else "BIDC_FoliageDark"))
        lx, ly = cx + rr * math.sin(phi) * math.cos(th), cy + rr * math.sin(phi) * math.sin(th)
        lz = z0 + 0.06 + (h - 0.08) * (math.cos(phi) ** 0.85) * (0.72 + 0.28 * (not is_in))
        ca, sa = math.cos(th + i * 0.6), math.sin(th + i * 0.6)
        mb.add_quad((lx - sz*ca, ly - sz*sa, lz - 0.06), (lx + sz*sa, ly - sz*ca, lz + 0.06),
                    (lx + sz*ca, ly + sz*sa, lz + 0.06), (lx - sz*sa, ly + sz*ca, lz - 0.06), m)


def build_materials():
    """Create full PBR procedural & packed-RGBA shader library for BIDC (16 packed images!)."""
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

    def brick_like(name, c1, c2, mortar, scale, bw, bh, msz, rough=0.72, off=0.5, bump=0.22, metal=0.0):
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

    # Exterior Materials (1:1 to architect_photo.jpg & sv_01..06 — deep warm Purdue red-brown brick!)
    brick_like("BIDC_Brick", (0.30, 0.095, 0.060), (0.21, 0.065, 0.042), (0.46, 0.43, 0.39), 1.0, 0.24, 0.075, 0.008, rough=0.88, off=0.5, bump=0.28)
    brick_like("BIDC_SilverACM", (0.64, 0.67, 0.70), (0.60, 0.63, 0.66), (0.24, 0.26, 0.29), 1.0, 2.20, 1.15, 0.014, rough=0.34, off=0.0, bump=0.14, metal=0.68)
    brick_like("BIDC_CharcoalACM", (0.14, 0.16, 0.18), (0.12, 0.14, 0.16), (0.06, 0.07, 0.08), 1.0, 2.10, 1.10, 0.012, rough=0.38, off=0.0, bump=0.12, metal=0.45)
    brick_like("BIDC_CorrugatedMetal", (0.56, 0.59, 0.62), (0.44, 0.47, 0.50), (0.22, 0.24, 0.26), 1.0, 4.0, 0.11, 0.012, rough=0.36, off=0.0, bump=0.28, metal=0.72)
    pbr("BIDC_AnodizedMullion", (0.72, 0.75, 0.78), rough=0.26, metal=0.84)
    pbr("BIDC_WhiteTPO", (0.86, 0.87, 0.88), rough=0.80)
    pbr("BIDC_Sidewalk", (0.74, 0.73, 0.69), rough=0.84)
    pbr("BIDC_Asphalt", (0.16, 0.17, 0.18), rough=0.90)
    pbr("BIDC_Mulch", (0.17, 0.11, 0.07), rough=0.95)
    pbr("BIDC_Lawn", (0.22, 0.37, 0.16), rough=0.92)
    pbr("BIDC_CastIron", (0.08, 0.09, 0.10), rough=0.38, metal=0.78)
    pbr("BIDC_YellowHydrant", (0.86, 0.72, 0.08), rough=0.38)
    pbr("BIDC_RedPipe", (0.68, 0.10, 0.10), rough=0.38)
    pbr("BIDC_BlueLight", (0.08, 0.42, 0.98), rough=0.18, emit=4.8)
    pbr("BIDC_Bark", (0.22, 0.17, 0.12), rough=0.92)
    pbr("BIDC_FoliageDark", (0.08, 0.21, 0.07), rough=0.78)
    pbr("BIDC_FoliageMid", (0.14, 0.30, 0.10), rough=0.74)
    pbr("BIDC_FoliageLight", (0.22, 0.39, 0.13), rough=0.70)

    # Interior Materials (1:1 to shive_n17/20/22/29/33!)
    brick_like("BIDC_ReclaimedOak", (0.48, 0.30, 0.14), (0.36, 0.21, 0.09), (0.18, 0.11, 0.05), 1.0, 1.45, 0.15, 0.006, rough=0.58, off=0.4, bump=0.16)
    brick_like("BIDC_RawSteel", (0.24, 0.26, 0.28), (0.34, 0.20, 0.13), (0.12, 0.13, 0.14), 1.0, 0.65, 1.20, 0.008, rough=0.48, off=0.3, bump=0.18, metal=0.74)
    brick_like("BIDC_TurquoiseCMU", (0.03, 0.56, 0.68), (0.02, 0.49, 0.61), (0.02, 0.36, 0.46), 1.0, 0.40, 0.20, 0.012, rough=0.72, off=0.5, bump=0.22)
    brick_like("BIDC_GreyCMU", (0.62, 0.64, 0.66), (0.56, 0.58, 0.60), (0.38, 0.40, 0.42), 1.0, 0.40, 0.20, 0.012, rough=0.78, off=0.5, bump=0.22)
    brick_like("BIDC_SubwayTile", (0.94, 0.94, 0.93), (0.91, 0.91, 0.90), (0.72, 0.73, 0.74), 1.0, 0.24, 0.11, 0.007, rough=0.22, off=0.5, bump=0.10)
    brick_like("BIDC_TileFloor", (0.76, 0.77, 0.78), (0.72, 0.73, 0.74), (0.56, 0.57, 0.58), 1.0, 0.45, 0.45, 0.008, rough=0.35, off=0.0, bump=0.06)
    pbr("BIDC_EpoxyFloor", (0.66, 0.68, 0.69), rough=0.26)
    pbr("BIDC_WhiteDrywall", (0.90, 0.90, 0.88), rough=0.82)
    pbr("BIDC_AcousticGrey", (0.64, 0.67, 0.69), rough=0.78)
    pbr("BIDC_GalvDuct", (0.76, 0.78, 0.80), rough=0.30, metal=0.82)
    pbr("BIDC_TurquoiseWall", (0.03, 0.54, 0.66), rough=0.55)
    pbr("BIDC_MagentaAccent", (0.66, 0.08, 0.34), rough=0.58)
    pbr("BIDC_LimeAccent", (0.48, 0.68, 0.14), rough=0.58)
    pbr("BIDC_SofaTurquoise", (0.04, 0.56, 0.68), rough=0.76)
    pbr("BIDC_SofaCharcoal", (0.18, 0.20, 0.23), rough=0.80)
    pbr("BIDC_SofaMagenta", (0.62, 0.10, 0.34), rough=0.76)
    pbr("BIDC_GoldOttoman", (0.82, 0.64, 0.18), rough=0.74)
    pbr("BIDC_WhiteLaminate", (0.92, 0.92, 0.90), rough=0.32)
    pbr("BIDC_Granite", (0.64, 0.64, 0.63), rough=0.26)
    pbr("BIDC_HaasRed", (0.68, 0.07, 0.10), rough=0.34)
    pbr("BIDC_ToolBlue", (0.16, 0.32, 0.52), rough=0.36, metal=0.55)
    pbr("BIDC_SafetyYellow", (0.92, 0.74, 0.08), rough=0.40)
    pbr("BIDC_Chrome", (0.86, 0.88, 0.90), rough=0.10, metal=0.96)
    pbr("BIDC_Stainless", (0.68, 0.70, 0.72), rough=0.22, metal=0.92)
    pbr("BIDC_Charcoal", (0.07, 0.08, 0.09), rough=0.46)
    pbr("BIDC_Porcelain", (0.96, 0.96, 0.95), rough=0.14)
    pbr("BIDC_Mirror", (0.90, 0.92, 0.94), rough=0.02, metal=0.98)
    pbr("BIDC_StallCharcoal", (0.28, 0.30, 0.34), rough=0.42)
    pbr("BIDC_LightEmit", (0.98, 0.98, 0.96), rough=0.18, emit=3.6)

    # Single-sheet Backfacing Clear Glazing (0 blocked glazing!)
    mg = bpy.data.materials.new("BIDC_Glass"); mg.use_nodes = True
    nt = mg.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); mix = nt.nodes.new("ShaderNodeMixShader")
    tr = nt.nodes.new("ShaderNodeBsdfTransparent"); tr.inputs["Color"].default_value = (0.86, 0.92, 0.95, 1.0)
    gl = nt.nodes.new("ShaderNodeBsdfGlossy"); gl.inputs["Color"].default_value = (0.74, 0.84, 0.90, 1.0); gl.inputs["Roughness"].default_value = 0.07
    geom = nt.nodes.new("ShaderNodeNewGeometry"); lp = nt.nodes.new("ShaderNodeLightPath")
    inv = nt.nodes.new("ShaderNodeMath"); inv.operation = "SUBTRACT"; inv.inputs[0].default_value = 1.0
    mul = nt.nodes.new("ShaderNodeMath"); mul.operation = "MULTIPLY"
    scl = nt.nodes.new("ShaderNodeMath"); scl.operation = "MULTIPLY"; scl.inputs[1].default_value = 0.24
    nt.links.new(geom.outputs["Backfacing"], inv.inputs[1]); nt.links.new(lp.outputs["Is Camera Ray"], mul.inputs[0]); nt.links.new(inv.outputs["Value"], mul.inputs[1])
    nt.links.new(mul.outputs["Value"], scl.inputs[0]); nt.links.new(scl.outputs["Value"], mix.inputs["Fac"])
    nt.links.new(tr.outputs["BSDF"], mix.inputs[1]); nt.links.new(gl.outputs["BSDF"], mix.inputs[2]); nt.links.new(mix.outputs["Shader"], out.inputs["Surface"])
    mats["BIDC_Glass"] = mg

    # Double-Sided Milky Acid-Etched Frosted Privacy Glass
    mf = bpy.data.materials.new("BIDC_FrostedGlass"); mf.use_nodes = True
    bf = mf.node_tree.nodes.get("Principled BSDF")
    bf.inputs["Base Color"].default_value = (0.90, 0.93, 0.95, 1.0); bf.inputs["Roughness"].default_value = 0.35
    bf.inputs["Emission Color"].default_value = (0.85, 0.90, 0.93, 1.0); bf.inputs["Emission Strength"].default_value = 0.45
    mats["BIDC_FrostedGlass"] = mf

    # All 16 Packed TrueType RGBA Image Materials
    tex_defs = [
        ("BIDC_Tex_CanopySign",    "tex_bidc_canopy_sign.png",     0.15, 0.25, True,  False),
        ("BIDC_Tex_VestibuleVinyl","tex_bidc_vestibule_vinyl.png", 0.0,  0.30, False, False),
        ("BIDC_Tex_Carpet",        "tex_bidc_carpet.png",          0.0,  0.90, False, True),
        ("BIDC_Tex_HaasLogo",      "tex_bidc_haas_logo.png",       0.0,  0.32, False, False),
        ("BIDC_Tex_HaasSim",       "tex_bidc_haas_sim.png",        0.45, 0.28, False, False),
        ("BIDC_Tex_CADScreen",     "tex_bidc_cad_screen.png",      1.20, 0.16, False, False),
        ("BIDC_Tex_SafetyBoard",   "tex_bidc_safety_board.png",    0.95, 0.20, False, False),
        ("BIDC_Tex_3DPrintBoard",  "tex_bidc_3dprint_board.png",   0.95, 0.20, False, False),
        ("BIDC_Tex_HotWorkSign",   "tex_bidc_hotwork_sign.png",    0.0,  0.34, False, False),
        ("BIDC_Tex_CafeMenu",      "tex_bidc_cafe_menu.png",       0.35, 0.28, False, False),
        ("BIDC_Tex_ConfScreen",    "tex_bidc_conf_screen.png",     1.05, 0.18, False, False),
        ("BIDC_Tex_OpsSign",       "tex_bidc_ops_sign.png",        0.0,  0.30, False, False),
        ("BIDC_Tex_Poster1",       "tex_bidc_gallery_poster1.png", 0.0,  0.34, False, False),
        ("BIDC_Tex_Poster2",       "tex_bidc_gallery_poster2.png", 0.0,  0.34, False, False),
        ("BIDC_Tex_Poster3",       "tex_bidc_gallery_poster3.png", 0.0,  0.34, False, False),
        ("BIDC_Tex_Emergency",     "tex_bidc_emergency.png",       0.0,  0.36, False, False),
    ]
    for mn, fn, em, rgh, use_alpha, tile in tex_defs:
        img = bpy.data.images.load(os.path.join(TEX_DIR, fn), check_existing=True)
        img.pack()
        m = bpy.data.materials.new(mn); m.use_nodes = True; nt = m.node_tree
        b = nt.nodes.get("Principled BSDF"); ti = nt.nodes.new("ShaderNodeTexImage")
        ti.image = img; ti.extension = "REPEAT" if tile else "CLIP"
        nt.links.new(ti.outputs["Color"], b.inputs["Base Color"])
        if use_alpha:
            nt.links.new(ti.outputs["Alpha"], b.inputs["Alpha"])
            b.inputs["Metallic"].default_value = 0.72
        b.inputs["Roughness"].default_value = rgh
        if em > 0:
            nt.links.new(ti.outputs["Color"], b.inputs["Emission Color"])
            b.inputs["Emission Strength"].default_value = em
        mats[mn] = m

    return mats
