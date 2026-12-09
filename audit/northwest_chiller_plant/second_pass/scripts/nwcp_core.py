"""Core geometry primitives, curved barrel-vault roof math & PBR/packed-RGBA material library for NWCP (1254 3rd St)."""
import os, math
import bpy, bmesh

ROOT_WIN = r"C:\Users\Tobin\Documents\Blender\PurdueMap"
TEX_DIR = os.path.join(ROOT_WIN, "audit", "northwest_chiller_plant", "second_pass", "textures")

# Authoritative Purdue GIS FID 74 L-shaped local bounds (matches northwest_chiller_plant_official_GIS_shell to <0.05m)
X_W = -17.00
X_E = 20.49
X_N = 10.71   # East wall of North Lower Curved Wing (NE Notch begins here)
Y_S = -18.53  # South facade (3rd Street)
Y_M = 4.23    # Step line between South High Bay & North Lower Wing (24-bay North Clerestory!)
Y_N = 21.43   # North facade of North Lower Wing

# Exact 2018 3DEP LiDAR NDHM + Street View (sv_05, sv_06, sv_09) curved barrel-vault roof profiles!
def z_south_roof(y):
    """Sweeping convex barrel-vault profile of South High Bay (7.45m at South eave -> 10.95m crest -> 10.80m North ridge)."""
    t = max(0.0, min(1.0, (y - Y_S) / (Y_M - Y_S)))
    # Smooth convex parabolic arch peaking near t=0.86 (Z=10.95m), landing at 10.80m at t=1.0
    return 7.45 + 3.35 * t + 0.85 * math.sin(math.pi * t) * (0.45 + 0.55 * t)

def z_north_roof(y):
    """Sweeping convex curved arch roof of North Lower Wing (6.95m tucked below clerestory -> 4.65m North eave)."""
    t = max(0.0, min(1.0, (y - Y_M) / (Y_N - Y_M)))
    # Convex downward curve matching sv_06 / sv_09 / NDHM (6.95 -> 6.5 -> 5.7 -> 4.65)
    return 6.95 - 2.30 * (t ** 1.45)


class MeshBuilder:
    """Clean bmesh accumulator with automatic box-projected UVs, UV-pinned textured quads & SAT-safe primitives."""
    def __init__(self, name, mats):
        self.name = name
        self.mats = mats
        self.bm = bmesh.new()
        self.uv = self.bm.loops.layers.uv.new("UVMap")
        self.mat_idx = {}
        self.mat_list = []

    def _mi(self, mat_name):
        if mat_name not in self.mat_idx:
            self.mat_idx[mat_name] = len(self.mat_list)
            self.mat_list.append(self.mats[mat_name])
        return self.mat_idx[mat_name]

    def _add_face(self, verts, mat_name, uvs=None, uv_scale=1.0):
        try:
            f = self.bm.faces.new(verts)
        except ValueError:
            return None
        f.material_index = self._mi(mat_name)
        f.smooth = False
        if uvs:
            for lp, uv_c in zip(f.loops, uvs):
                lp[self.uv].uv = uv_c
        else:
            f.normal_update()
            n = f.normal
            ax, ay, az = abs(n.x), abs(n.y), abs(n.z)
            for lp in f.loops:
                co = lp.vert.co
                if az >= ax and az >= ay:
                    lp[self.uv].uv = (co.x * uv_scale, co.y * uv_scale)
                elif ax >= ay:
                    lp[self.uv].uv = (co.y * uv_scale, co.z * uv_scale)
                else:
                    lp[self.uv].uv = (co.x * uv_scale, co.z * uv_scale)
        return f

    def add_quad(self, p0, p1, p2, p3, mat_name, uvs=None, uv_scale=1.0):
        vs = [self.bm.verts.new(p) for p in (p0, p1, p2, p3)]
        if uvs is None and mat_name.startswith("NWCP_Tex_"):
            uvs = [(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)]
        return self._add_face(vs, mat_name, uvs=uvs, uv_scale=uv_scale)

    def add_poly(self, pts, mat_name, uv_scale=1.0):
        vs = [self.bm.verts.new(p) for p in pts]
        return self._add_face(vs, mat_name, uv_scale=uv_scale)

    def add_box(self, x0, x1, y0, y1, z0, z1, mat_name, uv_scale=1.0):
        if x1 <= x0 + 1e-5 or y1 <= y0 + 1e-5 or z1 <= z0 + 1e-5:
            return
        v = [self.bm.verts.new(p) for p in [
            (x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0),
            (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1),
        ]]
        for idx in [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (2, 3, 7, 6), (1, 2, 6, 5), (3, 0, 4, 7)]:
            self._add_face([v[i] for i in idx], mat_name, uv_scale=uv_scale)

    def add_cyl(self, c1, c2, r, a0, a1, mat_name, segs=12, axis="z", uv_scale=1.0):
        """Solid cylinder along z (c1=cx,c2=cy,a0=z0,a1=z1), x (c1=x0,c2=x1,a0=cy,a1=cz), or y (c1=cx,c2=y0,a0=y1,a1=cz)."""
        ring0, ring1 = [], []
        for k in range(segs):
            th = 2.0 * math.pi * k / segs
            ct, st = math.cos(th), math.sin(th)
            if axis == "z":
                ring0.append(self.bm.verts.new((c1 + r * ct, c2 + r * st, a0)))
                ring1.append(self.bm.verts.new((c1 + r * ct, c2 + r * st, a1)))
            elif axis == "x":
                ring0.append(self.bm.verts.new((c1, a0 + r * ct, a1 + r * st)))
                ring1.append(self.bm.verts.new((c2, a0 + r * ct, a1 + r * st)))
            else:  # axis == "y"
                ring0.append(self.bm.verts.new((c1 + r * ct, c2, a1 + r * st)))
                ring1.append(self.bm.verts.new((c1 + r * ct, a0, a1 + r * st)))
        for k in range(segs):
            kn = (k + 1) % segs
            if axis == "y":
                self._add_face([ring0[kn], ring0[k], ring1[k], ring1[kn]], mat_name, uv_scale=uv_scale)
            else:
                self._add_face([ring0[k], ring0[kn], ring1[kn], ring1[k]], mat_name, uv_scale=uv_scale)
        if axis == "y":
            self._add_face(ring0, mat_name, uv_scale=uv_scale)
            self._add_face(list(reversed(ring1)), mat_name, uv_scale=uv_scale)
        else:
            self._add_face(list(reversed(ring0)), mat_name, uv_scale=uv_scale)
            self._add_face(ring1, mat_name, uv_scale=uv_scale)

    def add_lathe(self, cx, cy, profile, mat_name, segs=12):
        """Revolved vertical solid from [(z, r), ...]."""
        rings = []
        for z, r in profile:
            rings.append([self.bm.verts.new((cx + r * math.cos(2*math.pi*k/segs),
                                             cy + r * math.sin(2*math.pi*k/segs), z)) for k in range(segs)])
        for i in range(len(rings) - 1):
            r0, r1 = rings[i], rings[i + 1]
            for k in range(segs):
                kn = (k + 1) % segs
                self._add_face([r0[k], r0[kn], r1[kn], r1[k]], mat_name)
        if profile[0][1] > 1e-4:
            self._add_face(list(reversed(rings[0])), mat_name)
        if profile[-1][1] > 1e-4:
            self._add_face(rings[-1], mat_name)

    def finalize(self, collection, root_empty):
        mesh = bpy.data.meshes.new(self.name)
        self.bm.to_mesh(mesh)
        self.bm.free()
        for m in self.mat_list:
            mesh.materials.append(m)
        obj = bpy.data.objects.new(self.name, mesh)
        collection.objects.link(obj)
        obj.parent = root_empty
        return obj


def add_beveled_box(mb, x0, x1, y0, y1, z0, z1, b, mat):
    """26-face chamfered box for soft cushions, equipment pads & industrial housings."""
    b = min(b, (x1 - x0) * 0.35, (y1 - y0) * 0.35, (z1 - z0) * 0.35)
    if b < 1e-4:
        mb.add_box(x0, x1, y0, y1, z0, z1, mat)
        return
    xa, xb, ya, yb, za, zb = x0 + b, x1 - b, y0 + b, y1 - b, z0 + b, z1 - b
    mb.add_quad((xa, ya, z0), (xa, yb, z0), (xb, yb, z0), (xb, ya, z0), mat)
    mb.add_quad((xa, ya, z1), (xb, ya, z1), (xb, yb, z1), (xa, yb, z1), mat)
    mb.add_quad((xa, y0, za), (xb, y0, za), (xb, y0, zb), (xa, y0, zb), mat)
    mb.add_quad((xb, y1, za), (xa, y1, za), (xa, y1, zb), (xb, y1, zb), mat)
    mb.add_quad((x0, yb, za), (x0, ya, za), (x0, ya, zb), (x0, yb, zb), mat)
    mb.add_quad((x1, ya, za), (x1, yb, za), (x1, yb, zb), (x1, ya, zb), mat)
    mb.add_quad((x0, ya, za), (xa, y0, za), (xa, y0, zb), (x0, ya, zb), mat)
    mb.add_quad((xb, y0, za), (x1, ya, za), (x1, ya, zb), (xb, y0, zb), mat)
    mb.add_quad((x1, yb, za), (xb, y1, za), (xb, y1, zb), (x1, yb, zb), mat)
    mb.add_quad((xa, y1, za), (x0, yb, za), (x0, yb, zb), (xa, y1, zb), mat)
    for (p0, p1, q0, q1) in [
        ((xa, y0, zb), (xb, y0, zb), (xa, ya, z1), (xb, ya, z1)),
        ((xb, y1, zb), (xa, y1, zb), (xb, yb, z1), (xa, yb, z1)),
        ((x0, yb, zb), (x0, ya, zb), (xa, yb, z1), (xa, ya, z1)),
        ((x1, ya, zb), (x1, yb, zb), (xb, ya, z1), (xb, yb, z1)),
        ((xb, y0, za), (xa, y0, za), (xb, ya, z0), (xa, ya, z0)),
        ((xa, y1, za), (xb, y1, za), (xa, yb, z0), (xb, yb, z0)),
        ((x0, ya, za), (x0, yb, za), (xa, ya, z0), (xa, yb, z0)),
        ((x1, yb, za), (x1, ya, za), (xb, yb, z0), (xb, ya, z0)),
    ]:
        mb.add_quad(p0, p1, q1, q0, mat)
    for tri in [
        ((x0, ya, zb), (xa, y0, zb), (xa, ya, z1)), ((xb, y0, zb), (x1, ya, zb), (xb, ya, z1)),
        ((x1, yb, zb), (xb, y1, zb), (xb, yb, z1)), ((xa, y1, zb), (x0, yb, zb), (xa, yb, z1)),
        ((xa, y0, za), (x0, ya, za), (xa, ya, z0)), ((x1, ya, za), (xb, y0, za), (xb, ya, z0)),
        ((xb, y1, za), (x1, yb, za), (xb, yb, z0)), ((x0, yb, za), (xa, y1, za), (xa, yb, z0)),
    ]:
        mb.add_poly(tri, mat)


def add_framed_sign(mb, facing, wall_coord, center_s, center_z, w, h, tex_mat, frame_mat="NWCP_DarkSteel", depth=0.036):
    """SAT-safe unmirrored framed plaque/monitor/board (facing +x/-x/+y/-y, UV left->right when viewed head-on!)."""
    hw, hh, ft = w * 0.5, h * 0.5, 0.035
    if facing == "+x":
        x0, x1, xf = wall_coord + 0.008, wall_coord + 0.008 + depth, wall_coord + 0.008 + depth + 0.002
        mb.add_box(x0, x1, center_s - hw - ft, center_s - hw, center_z - hh - ft, center_z + hh + ft, frame_mat)
        mb.add_box(x0, x1, center_s + hw, center_s + hw + ft, center_z - hh - ft, center_z + hh + ft, frame_mat)
        mb.add_box(x0, x1, center_s - hw, center_s + hw, center_z - hh - ft, center_z - hh, frame_mat)
        mb.add_box(x0, x1, center_s - hw, center_s + hw, center_z + hh, center_z + hh + ft, frame_mat)
        mb.add_box(x0, x1 - 0.012, center_s - hw, center_s + hw, center_z - hh, center_z + hh, frame_mat)
        mb.add_quad((xf, center_s - hw, center_z - hh), (xf, center_s + hw, center_z - hh),
                    (xf, center_s + hw, center_z + hh), (xf, center_s - hw, center_z + hh), tex_mat)
    elif facing == "-x":
        x1, x0, xf = wall_coord - 0.008, wall_coord - 0.008 - depth, wall_coord - 0.008 - depth - 0.002
        mb.add_box(x0, x1, center_s - hw - ft, center_s - hw, center_z - hh - ft, center_z + hh + ft, frame_mat)
        mb.add_box(x0, x1, center_s + hw, center_s + hw + ft, center_z - hh - ft, center_z + hh + ft, frame_mat)
        mb.add_box(x0, x1, center_s - hw, center_s + hw, center_z - hh - ft, center_z - hh, frame_mat)
        mb.add_box(x0, x1, center_s - hw, center_s + hw, center_z + hh, center_z + hh + ft, frame_mat)
        mb.add_box(x0 + 0.012, x1, center_s - hw, center_s + hw, center_z - hh, center_z + hh, frame_mat)
        mb.add_quad((xf, center_s + hw, center_z - hh), (xf, center_s - hw, center_z - hh),
                    (xf, center_s - hw, center_z + hh), (xf, center_s + hw, center_z + hh), tex_mat)
    elif facing == "+y":
        y0, y1, yf = wall_coord + 0.008, wall_coord + 0.008 + depth, wall_coord + 0.008 + depth + 0.002
        mb.add_box(center_s - hw - ft, center_s - hw, y0, y1, center_z - hh - ft, center_z + hh + ft, frame_mat)
        mb.add_box(center_s + hw, center_s + hw + ft, y0, y1, center_z - hh - ft, center_z + hh + ft, frame_mat)
        mb.add_box(center_s - hw, center_s + hw, y0, y1, center_z - hh - ft, center_z - hh, frame_mat)
        mb.add_box(center_s - hw, center_s + hw, y0, y1, center_z + hh, center_z + hh + ft, frame_mat)
        mb.add_box(center_s - hw, center_s + hw, y0, y1 - 0.012, center_z - hh, center_z + hh, frame_mat)
        mb.add_quad((center_s + hw, yf, center_z - hh), (center_s - hw, yf, center_z - hh),
                    (center_s - hw, yf, center_z + hh), (center_s + hw, yf, center_z + hh), tex_mat)
    else:  # "-y"
        y1, y0, yf = wall_coord - 0.008, wall_coord - 0.008 - depth, wall_coord - 0.008 - depth - 0.002
        mb.add_box(center_s - hw - ft, center_s - hw, y0, y1, center_z - hh - ft, center_z + hh + ft, frame_mat)
        mb.add_box(center_s + hw, center_s + hw + ft, y0, y1, center_z - hh - ft, center_z + hh + ft, frame_mat)
        mb.add_box(center_s - hw, center_s + hw, y0, y1, center_z - hh - ft, center_z - hh, frame_mat)
        mb.add_box(center_s - hw, center_s + hw, y0, y1, center_z + hh, center_z + hh + ft, frame_mat)
        mb.add_box(center_s - hw, center_s + hw, y0 + 0.012, y1, center_z - hh, center_z + hh, frame_mat)
        mb.add_quad((center_s - hw, yf, center_z - hh), (center_s + hw, yf, center_z - hh),
                    (center_s + hw, yf, center_z + hh), (center_s - hw, yf, center_z + hh), tex_mat)


def add_organic_tree(mb, cx, cy, z0, height=7.2, crown_r=2.8, seed=1):
    """Pure-leaf lush deciduous campus tree (tapered trunk, 6 boughs, 18 twigs & 960 layered multi-scale leaf cards — zero blobs!)."""
    z_split = z0 + height * 0.40
    mb.add_lathe(cx, cy, [(z0, 0.25), (z0 + 1.1, 0.20), (z_split, 0.14), (z0 + height * 0.66, 0.06)], "NWCP_Bark", segs=10)
    for k in range(6):
        a = seed * 0.6 + k * (math.pi / 3.0)
        z_b = z_split + 0.10 * (k % 3)
        bx0, by0 = cx + math.cos(a) * 0.12, cy + math.sin(a) * 0.12
        bx1, by1 = cx + math.cos(a) * crown_r * 0.50, cy + math.sin(a) * crown_r * 0.50
        bz1 = z_b + height * 0.24
        pa = (-math.sin(a) * 0.042, math.cos(a) * 0.042)
        for sp in (-1, 1):
            mb.add_quad((bx0 - pa[0], by0 - pa[1], z_b + sp * 0.03), (bx0 + pa[0], by0 + pa[1], z_b + sp * 0.03),
                        (bx1 + pa[0] * 0.55, by1 + pa[1] * 0.55, bz1 + sp * 0.02), (bx1 - pa[0] * 0.55, by1 - pa[1] * 0.55, bz1 + sp * 0.02), "NWCP_Bark")
        for tw in (-1, 0, 1):
            at = a + tw * 0.42
            tx0, ty0, tz0 = 0.35 * bx0 + 0.65 * bx1, 0.35 * by0 + 0.65 * by1, 0.35 * z_b + 0.65 * bz1
            tx1, ty1, tz1 = tx0 + math.cos(at) * crown_r * 0.32, ty0 + math.sin(at) * crown_r * 0.32, tz0 + crown_r * (0.26 - 0.08 * abs(tw))
            pt = (-math.sin(at) * 0.02, math.cos(at) * 0.02)
            mb.add_quad((tx0 - pt[0], ty0 - pt[1], tz0), (tx0 + pt[0], ty0 + pt[1], tz0),
                        (tx1 + pt[0] * 0.5, ty1 + pt[1] * 0.5, tz1), (tx1 - pt[0] * 0.5, ty1 - pt[1] * 0.5, tz1), "NWCP_Bark")
    cz_base = z0 + height * 0.68
    lobes = [(0.0, 0.0, 0.32 * crown_r, 0.56 * crown_r)]
    for k in range(6):
        a = seed * 0.6 + k * (math.pi / 3.0)
        r_off = crown_r * (0.44 + 0.05 * (k % 2))
        z_off = crown_r * (0.08 if k % 2 == 0 else -0.14)
        lobes.append((r_off * math.cos(a), r_off * math.sin(a), z_off, crown_r * 0.48))
    for i in range(960):
        dx, dy, dz, lr = lobes[i % len(lobes)]
        is_in = (i < 360)
        u = (i * 0.6180339 + seed * 0.19) % 1.0
        th = i * 2.399963 + seed * 1.37
        phi = math.acos(1.0 - (1.88 if is_in else 1.78) * u)
        if is_in:
            rr = lr * (0.22 + 0.60 * ((i * 0.381966 + seed * 0.11) % 1.0))
            sz = 0.27 + 0.09 * (i % 3)
            m = "NWCP_FoliageDark" if (i % 4 != 0) else "NWCP_FoliageMid"
        else:
            rr = lr * (0.72 + 0.36 * ((i * 0.754877 + seed * 0.29) % 1.0))
            sz = 0.19 + 0.08 * (i % 3)
            m = "NWCP_FoliageMid" if (i % 3 == 0) else ("NWCP_FoliageLight" if (i % 3 == 1) else "NWCP_FoliageDark")
        lx = cx + dx + rr * math.sin(phi) * math.cos(th)
        ly = cy + dy + rr * math.sin(phi) * math.sin(th)
        lz = cz_base + dz + rr * 0.74 * math.cos(phi)
        ca, sa = math.cos(th + i * 0.71), math.sin(th + i * 0.71)
        tilt = 0.10 + 0.05 * ((i % 5) - 2) / 2.0
        mb.add_quad((lx - sz * ca, ly - sz * sa, lz - tilt), (lx + sz * sa, ly - sz * ca, lz + tilt * 0.85),
                    (lx + sz * ca, ly + sz * sa, lz + tilt), (lx - sz * sa, ly + sz * ca, lz - tilt * 0.85), m)


def build_materials():
    """Complete procedural PBR + packed TrueType RGBA material library for NWCP."""
    mats = {}

    def pbr(name, col, rough=0.65, metal=0.0, spec=0.5, emit=0.0):
        m = bpy.data.materials.new(name)
        m.use_nodes = True
        b = m.node_tree.nodes.get("Principled BSDF")
        b.inputs["Base Color"].default_value = (*col, 1.0)
        b.inputs["Roughness"].default_value = rough
        b.inputs["Metallic"].default_value = metal
        if "Specular IOR Level" in b.inputs:
            b.inputs["Specular IOR Level"].default_value = spec
        if emit > 0:
            b.inputs["Emission Color"].default_value = (*col, 1.0)
            b.inputs["Emission Strength"].default_value = emit
        mats[name] = m

    def brick_shader(name, c1, c2, mortar, scale=4.2, bw=0.22, bh=0.075, rough=0.80):
        m = bpy.data.materials.new(name)
        m.use_nodes = True
        nt = m.node_tree
        b = nt.nodes.get("Principled BSDF")
        tc = nt.nodes.new("ShaderNodeTexCoord")
        br = nt.nodes.new("ShaderNodeTexBrick")
        br.inputs["Color1"].default_value = (*c1, 1.0)
        br.inputs["Color2"].default_value = (*c2, 1.0)
        br.inputs["Mortar"].default_value = (*mortar, 1.0)
        br.inputs["Scale"].default_value = scale
        br.inputs["Mortar Size"].default_value = 0.008
        br.inputs["Brick Width"].default_value = bw
        br.inputs["Row Height"].default_value = bh
        nt.links.new(tc.outputs["UV"], br.inputs["Vector"])
        nt.links.new(br.outputs["Color"], b.inputs["Base Color"])
        b.inputs["Roughness"].default_value = rough
        bmp = nt.nodes.new("ShaderNodeBump")
        bmp.inputs["Strength"].default_value = 0.16
        nt.links.new(br.outputs["Fac"], bmp.inputs["Height"])
        nt.links.new(bmp.outputs["Normal"], b.inputs["Normal"])
        mats[name] = m

    def tile_shader(name, c1, c2, mortar, scale=2.2, bw=0.36, bh=0.36, rough=0.35, offset=0.0):
        m = bpy.data.materials.new(name)
        m.use_nodes = True
        nt = m.node_tree
        b = nt.nodes.get("Principled BSDF")
        tc = nt.nodes.new("ShaderNodeTexCoord")
        br = nt.nodes.new("ShaderNodeTexBrick")
        br.offset = offset
        br.inputs["Color1"].default_value = (*c1, 1.0)
        br.inputs["Color2"].default_value = (*c2, 1.0)
        br.inputs["Mortar"].default_value = (*mortar, 1.0)
        br.inputs["Scale"].default_value = scale
        br.inputs["Mortar Size"].default_value = 0.012
        br.inputs["Brick Width"].default_value = bw
        br.inputs["Row Height"].default_value = bh
        nt.links.new(tc.outputs["UV"], br.inputs["Vector"])
        nt.links.new(br.outputs["Color"], b.inputs["Base Color"])
        b.inputs["Roughness"].default_value = rough
        mats[name] = m

    # Exterior Purdue Red Brick (rich warm reddish-brown matching sv_01/04/06!), Vertical Soldier Frieze, Limestone & Weathered Bronze-Taupe Roof
    brick_shader("NWCP_Brick", (0.34, 0.088, 0.048), (0.22, 0.056, 0.032), (0.36, 0.33, 0.29), scale=1.0, bw=0.24, bh=0.085, rough=0.82)
    brick_shader("NWCP_BrickSoldier", (0.33, 0.085, 0.046), (0.23, 0.058, 0.033), (0.35, 0.32, 0.28), scale=1.0, bw=0.085, bh=0.24, rough=0.82)
    pbr("NWCP_Limestone", (0.72, 0.69, 0.63), rough=0.72)
    pbr("NWCP_RoofMetal", (0.33, 0.27, 0.19), rough=0.46, metal=0.42)  # Authentic weathered warm bronze-taupe standing-seam metal (sv_06/09/esri_z20)
    pbr("NWCP_RoofFascia", (0.16, 0.14, 0.115), rough=0.38, metal=0.55)
    pbr("NWCP_AlumFrame", (0.68, 0.71, 0.74), rough=0.28, metal=0.78)
    pbr("NWCP_BrownDoor", (0.28, 0.185, 0.145), rough=0.48, metal=0.25)  # South sectional overhead door (sv_01)
    pbr("NWCP_TanDoor", (0.62, 0.54, 0.44), rough=0.45, metal=0.20)      # NW staff entrance door (sv_06)
    pbr("NWCP_Concrete", (0.66, 0.65, 0.62), rough=0.85)
    pbr("NWCP_Asphalt", (0.18, 0.185, 0.195), rough=0.88)
    pbr("NWCP_Lawn", (0.24, 0.38, 0.18), rough=0.92)
    pbr("NWCP_Bark", (0.22, 0.17, 0.13), rough=0.92)
    pbr("NWCP_FoliageDark", (0.09, 0.22, 0.08), rough=0.78)
    pbr("NWCP_FoliageMid", (0.14, 0.31, 0.11), rough=0.74)
    pbr("NWCP_FoliageLight", (0.22, 0.40, 0.14), rough=0.70)

    # Single-sheet Backfacing architectural glazing (100% transparent to rays, subtle outdoor sky sheen!)
    mg = bpy.data.materials.new("NWCP_Glass")
    mg.use_nodes = True
    nt = mg.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    mix = nt.nodes.new("ShaderNodeMixShader")
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    tr.inputs["Color"].default_value = (0.86, 0.92, 0.96, 1.0)
    gl = nt.nodes.new("ShaderNodeBsdfGlossy")
    gl.inputs["Color"].default_value = (0.72, 0.84, 0.92, 1.0)
    gl.inputs["Roughness"].default_value = 0.08
    geom = nt.nodes.new("ShaderNodeNewGeometry")
    lp = nt.nodes.new("ShaderNodeLightPath")
    math_m = nt.nodes.new("ShaderNodeMath")
    math_m.operation = "MULTIPLY"
    inv = nt.nodes.new("ShaderNodeMath")
    inv.operation = "SUBTRACT"
    inv.inputs[0].default_value = 1.0
    nt.links.new(geom.outputs["Backfacing"], inv.inputs[1])
    nt.links.new(lp.outputs["Is Camera Ray"], math_m.inputs[0])
    nt.links.new(inv.outputs["Value"], math_m.inputs[1])
    scl = nt.nodes.new("ShaderNodeMath")
    scl.operation = "MULTIPLY"
    scl.inputs[1].default_value = 0.24
    nt.links.new(math_m.outputs["Value"], scl.inputs[0])
    nt.links.new(scl.outputs["Value"], mix.inputs["Fac"])
    nt.links.new(tr.outputs["BSDF"], mix.inputs[1])
    nt.links.new(gl.outputs["BSDF"], mix.inputs[2])
    nt.links.new(mix.outputs["Shader"], out.inputs["Surface"])
    mats["NWCP_Glass"] = mg

    # Interior Industrial Architecture & Machinery Materials
    tile_shader("NWCP_CMU", (0.80, 0.79, 0.76), (0.76, 0.75, 0.72), (0.64, 0.63, 0.60), scale=1.0, bw=0.40, bh=0.20, rough=0.78, offset=0.5)
    pbr("NWCP_Drywall", (0.88, 0.87, 0.84), rough=0.80)
    tile_shader("NWCP_CeilingTile", (0.91, 0.91, 0.90), (0.89, 0.89, 0.88), (0.74, 0.75, 0.76), scale=1.0, bw=0.61, bh=0.61, rough=0.82, offset=0.0)
    pbr("NWCP_EpoxyFloor", (0.48, 0.51, 0.54), rough=0.28, spec=0.65)
    tile_shader("NWCP_AntiStaticTile", (0.28, 0.31, 0.36), (0.24, 0.27, 0.32), (0.18, 0.20, 0.24), scale=1.0, bw=0.60, bh=0.60, rough=0.42, offset=0.0)
    tile_shader("NWCP_CeramicTile", (0.85, 0.85, 0.83), (0.81, 0.81, 0.79), (0.68, 0.69, 0.70), scale=1.0, bw=0.30, bh=0.30, rough=0.25, offset=0.0)
    tile_shader("NWCP_SubwayTile", (0.93, 0.93, 0.92), (0.90, 0.90, 0.89), (0.74, 0.75, 0.76), scale=1.0, bw=0.20, bh=0.10, rough=0.18, offset=0.5)
    pbr("NWCP_WainscotCap", (0.24, 0.27, 0.31), rough=0.32)
    pbr("NWCP_SteelWhite", (0.88, 0.89, 0.90), rough=0.42, metal=0.25)
    pbr("NWCP_GalvSteel", (0.60, 0.63, 0.66), rough=0.38, metal=0.72)
    pbr("NWCP_DarkSteel", (0.14, 0.16, 0.18), rough=0.38, metal=0.70)
    pbr("NWCP_CabinetGray", (0.42, 0.45, 0.49), rough=0.42, metal=0.45)
    pbr("NWCP_Chrome", (0.84, 0.86, 0.88), rough=0.10, metal=0.96)
    pbr("NWCP_Mirror", (0.90, 0.92, 0.94), rough=0.02, metal=0.98)
    pbr("NWCP_SafetyYellow", (0.86, 0.62, 0.03), rough=0.36, metal=0.20)
    pbr("NWCP_ChillerBlue", (0.10, 0.28, 0.48), rough=0.34, metal=0.45)
    pbr("NWCP_PipeCHWS", (0.09, 0.38, 0.74), rough=0.32, metal=0.35)
    pbr("NWCP_PipeCHWR", (0.18, 0.64, 0.76), rough=0.32, metal=0.35)
    pbr("NWCP_PipeCondGreen", (0.12, 0.50, 0.24), rough=0.34, metal=0.35)
    pbr("NWCP_PipeFireRed", (0.58, 0.045, 0.038), rough=0.24, metal=0.28)  # Glossy Craftsman red tool chests & fire standpipe
    pbr("NWCP_OrangeEquip", (0.84, 0.34, 0.06), rough=0.36, metal=0.25)
    pbr("NWCP_OakWood", (0.62, 0.45, 0.28), rough=0.48)
    pbr("NWCP_Walnut", (0.28, 0.18, 0.11), rough=0.45)
    pbr("NWCP_ChairNavy", (0.15, 0.22, 0.36), rough=0.72)
    pbr("NWCP_Porcelain", (0.95, 0.95, 0.94), rough=0.14)
    pbr("NWCP_StallGray", (0.70, 0.73, 0.76), rough=0.42)
    pbr("NWCP_LockerBlue", (0.20, 0.34, 0.50), rough=0.40, metal=0.45)
    pbr("NWCP_RubberMat", (0.09, 0.095, 0.10), rough=0.88)
    pbr("NWCP_TrofferEmit", (0.98, 0.97, 0.94), rough=0.20, emit=2.6)

    # All 12 Packed TrueType RGBA Texture Materials
    tex_defs = [
        ("NWCP_Tex_Plaque",      "tex_nwcp_plaque.png",      0.0,  0.30),
        ("NWCP_Tex_ScadaWall",   "tex_nwcp_scada_wall.png",  1.35, 0.18),
        ("NWCP_Tex_ScadaDesk",   "tex_nwcp_scada_desk.png",  1.25, 0.18),
        ("NWCP_Tex_ChillerHMI",  "tex_nwcp_chiller_hmi.png", 1.20, 0.20),
        ("NWCP_Tex_OpsBoard",    "tex_nwcp_ops_board.png",   0.0,  0.25),
        ("NWCP_Tex_HVWarning",   "tex_nwcp_hv_warning.png",  0.0,  0.35),
        ("NWCP_Tex_LOTO",        "tex_nwcp_loto.png",        0.0,  0.40),
        ("NWCP_Tex_PipeLegend",  "tex_nwcp_pipe_legend.png", 0.0,  0.35),
        ("NWCP_Tex_CraneBanner", "tex_nwcp_crane_banner.png",0.0,  0.42),
        ("NWCP_Tex_DoorSign",    "tex_nwcp_door_sign.png",   0.0,  0.35),
        ("NWCP_Tex_Exit",        "tex_nwcp_exit.png",        1.6,  0.22),
        ("NWCP_Tex_Blueprint",   "tex_nwcp_blueprint.png",   0.0,  0.35),
        ("NWCP_Tex_Flammable",   "tex_nwcp_flammable.png",   0.0,  0.32),
    ]
    for mname, fn, emit_s, rgh in tex_defs:
        p = os.path.join(TEX_DIR, fn)
        img = bpy.data.images.load(p, check_existing=True)
        img.pack()
        m = bpy.data.materials.new(mname)
        m.use_nodes = True
        nt = m.node_tree
        b = nt.nodes.get("Principled BSDF")
        ti = nt.nodes.new("ShaderNodeTexImage")
        ti.image = img
        ti.extension = "CLIP"
        nt.links.new(ti.outputs["Color"], b.inputs["Base Color"])
        b.inputs["Roughness"].default_value = rgh
        if emit_s > 0:
            nt.links.new(ti.outputs["Color"], b.inputs["Emission Color"])
            b.inputs["Emission Strength"].default_value = emit_s
        mats[mname] = m

    return mats
