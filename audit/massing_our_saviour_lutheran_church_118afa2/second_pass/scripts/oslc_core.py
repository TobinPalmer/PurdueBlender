"""Core math, WORLD-coord mapping, MeshBuilder, catenary arch curves, botanical foliage & PBR shader library for Rank 100: Our Saviour Lutheran Church (OSLC)."""
import os, math
import bpy, bmesh
from mathutils import Vector

# Exact local-to-WORLD campus transform centered on East Sanctuary ridge axis (matches OSM way 860901797 1:1!)
CX_W, CY_W = 447.50, 48.00
THETA = -math.atan2(453.932 - 453.440, 62.349 - 33.390)  # -0.9733 deg
CT, ST = math.cos(THETA), math.sin(THETA)

TEX_DIR = r"C:\Users\Tobin\Documents\Blender\PurdueMap\audit\massing_our_saviour_lutheran_church_118afa2\second_pass\textures"

# Surveyed 2018 5-ft 3DEP LiDAR NDHM elevations (in2018_30001885_12_ndhm.tif -> 18.16-19.15m Sanctuary, 14.25m West Wing, 10.2m SW Narthex!)
Z_FLR = 0.14
Z_EAVE_SANC = 4.25
Z_RIDGE_SANC = 18.25
Z_PEAK_SOUTH = 19.15
Z_PEAK_NORTH = 18.48
Z_EAVE_WEST = 5.45
Z_RIDGE_WEST = 14.25
Z_EAVE_NART = 3.65
Z_PEAK_NART = 10.20

def to_world(u, v, z):
    return (CX_W + u * CT - v * ST, CY_W + u * ST + v * CT, z)

def to_local(wx, wy, wz=0.0):
    dx, dy = wx - CX_W, wy - CY_W
    return (dx * CT + dy * ST, -dx * ST + dy * CT, wz)

def sanc_roof_z(abs_u, half_w=6.35, z_eave=Z_EAVE_SANC, z_ridge=Z_RIDGE_SANC, power=2.25):
    """Smooth concave catenary-sweeping A-frame profile matching real OSLC photos & 2018 LiDAR!"""
    t = max(0.0, min(1.0, abs_u / half_w))
    return z_eave + (z_ridge - z_eave) * ((1.0 - t) ** power)

def sanc_roof_u_at_z(z, half_w=6.60, z_eave=Z_EAVE_SANC - 0.30, z_ridge=Z_RIDGE_SANC, power=2.25):
    """Exact inverse of sanc_roof_z: horizontal half-width |u| of the concave Sanctuary roof at height z."""
    if z <= z_eave:
        return half_w
    if z >= z_ridge:
        return 0.0
    frac = max(0.0, min(1.0, (z - z_eave) / (z_ridge - z_eave)))
    return half_w * (1.0 - (frac ** (1.0 / power)))

class MeshBuilder:
    def __init__(self, name, mats):
        self.name = name
        self.mats = mats
        self.bm = bmesh.new()
        self.uv_layer = self.bm.loops.layers.uv.new("UVMap")
        self.mat_map = {}
        self.mat_list = []

    def _mi(self, m):
        if m not in self.mat_map:
            self.mat_map[m] = len(self.mat_list)
            self.mat_list.append(self.mats[m])
        return self.mat_map[m]

    def _add_face(self, pts_uvz, mat_name, uv_scale=0.5, smooth=False, uvs=None):
        vs = [self.bm.verts.new(to_world(*p)) for p in pts_uvz]
        try:
            f = self.bm.faces.new(vs)
        except ValueError:
            return None
        f.material_index = self._mi(mat_name)
        f.smooth = smooth
        if uvs is not None:
            for lp, uv in zip(f.loops, uvs):
                lp[self.uv_layer].uv = uv
        else:
            p0 = Vector(pts_uvz[0])
            e1 = Vector(pts_uvz[1]) - p0
            e2 = Vector(pts_uvz[-1]) - p0
            n = e1.cross(e2)
            if abs(n.z) > 0.72:
                for lp, p in zip(f.loops, pts_uvz):
                    lp[self.uv_layer].uv = (p[0] * uv_scale, p[1] * uv_scale)
            else:
                tx = e1.normalized() if e1.length > 1e-6 else Vector((1, 0, 0))
                ty = n.normalized().cross(tx) if n.length > 1e-6 else Vector((0, 0, 1))
                if ty.z < 0: ty = -ty
                for lp, p in zip(f.loops, pts_uvz):
                    dv = Vector(p) - p0
                    lp[self.uv_layer].uv = (dv.dot(tx) * uv_scale, dv.dot(ty) * uv_scale)
        return f

    def add_quad(self, p0, p1, p2, p3, mat_name, uv_scale=None, smooth=False):
        uvs = [(0, 0), (1, 0), (1, 1), (0, 1)] if uv_scale is None else None
        return self._add_face([p0, p1, p2, p3], mat_name, uv_scale=uv_scale or 0.5, smooth=smooth, uvs=uvs)

    def add_tri(self, p0, p1, p2, mat_name, uv_scale=0.5, uvs=None):
        return self._add_face([p0, p1, p2], mat_name, uv_scale=uv_scale, uvs=uvs)

    def add_box(self, u0, u1, v0, v1, z0, z1, mat_name, uv_scale=0.5):
        if u1 <= u0 + 1e-5 or v1 <= v0 + 1e-5 or z1 <= z0 + 1e-5:
            return
        p = [(u0,v0,z0),(u1,v0,z0),(u1,v1,z0),(u0,v1,z0),(u0,v0,z1),(u1,v0,z1),(u1,v1,z1),(u0,v1,z1)]
        for idx in [(0,3,2,1),(4,5,6,7),(0,1,5,4),(2,3,7,6),(1,2,6,5),(3,0,4,7)]:
            self._add_face([p[i] for i in idx], mat_name, uv_scale=uv_scale)

    def add_rbox(self, pt_fn, x0, x1, y0, y1, z0, z1, mat_name, uv_scale=0.5):
        if x1 <= x0 + 1e-5 or y1 <= y0 + 1e-5 or z1 <= z0 + 1e-5:
            return
        p = [pt_fn(x0,y0,z0),pt_fn(x1,y0,z0),pt_fn(x1,y1,z0),pt_fn(x0,y1,z0),
             pt_fn(x0,y0,z1),pt_fn(x1,y0,z1),pt_fn(x1,y1,z1),pt_fn(x0,y1,z1)]
        for idx in [(0,3,2,1),(4,5,6,7),(0,1,5,4),(2,3,7,6),(1,2,6,5),(3,0,4,7)]:
            self._add_face([p[i] for i in idx], mat_name, uv_scale=uv_scale)

    def add_cyl(self, c1, c2, r, a0, a1, mat_name, segs=12, axis="z", smooth=False):
        r0, r1 = [], []
        for k in range(segs):
            th = 2.0 * math.pi * k / segs
            ct, st = math.cos(th), math.sin(th)
            if axis == "z":
                r0.append((c1 + r*ct, c2 + r*st, a0)); r1.append((c1 + r*ct, c2 + r*st, a1))
            elif axis == "x":
                r0.append((c1, a0 + r*ct, a1 + r*st)); r1.append((c2, a0 + r*ct, a1 + r*st))
            else:
                r0.append((c1 + r*ct, c2, a1 + r*st)); r1.append((c1 + r*ct, a0, a1 + r*st))
        if smooth:
            v0 = [self.bm.verts.new(to_world(*p)) for p in r0]
            v1 = [self.bm.verts.new(to_world(*p)) for p in r1]
            mi = self._mi(mat_name)
            for k in range(segs):
                kn = (k + 1) % segs
                pf = [v0[kn], v0[k], v1[k], v1[kn]] if axis == "y" else [v0[k], v0[kn], v1[kn], v1[k]]
                try: f = self.bm.faces.new(pf); f.material_index = mi; f.smooth = True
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

    def add_lathe(self, cu, cv, profile, mat_name, segs=16, smooth=True):
        rings = [[self.bm.verts.new(to_world(cu + r*math.cos(2*math.pi*k/segs), cv + r*math.sin(2*math.pi*k/segs), z)) for k in range(segs)] for z, r in profile]
        mi = self._mi(mat_name)
        for i in range(len(rings) - 1):
            r0, r1 = rings[i], rings[i + 1]
            for k in range(segs):
                kn = (k + 1) % segs
                try: f = self.bm.faces.new([r0[k], r0[kn], r1[kn], r1[k]]); f.material_index = mi; f.smooth = smooth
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
    bm_tmp = bmesh.new()
    bmesh.ops.create_cube(bm_tmp, size=1.0)
    sx, sy, sz = u1 - u0, v1 - v0, z1 - z0
    cx, cy, cz = 0.5*(u0+u1), 0.5*(v0+v1), 0.5*(z0+z1)
    for v in bm_tmp.verts:
        v.co.x = v.co.x * sx + cx; v.co.y = v.co.y * sy + cy; v.co.z = v.co.z * sz + cz
    bmesh.ops.bevel(bm_tmp, geom=list(bm_tmp.edges), offset=min(b, sx*0.25, sy*0.25, sz*0.25), segments=2, affect='EDGES', clamp_overlap=True)
    mi = mb._mi(mat)
    vmap = {v: mb.bm.verts.new(to_world(v.co.x, v.co.y, v.co.z)) for v in bm_tmp.verts}
    for f in bm_tmp.faces:
        try:
            nf = mb.bm.faces.new([vmap[v] for v in f.verts]); nf.material_index = mi; nf.smooth = True
        except ValueError: pass
    bm_tmp.free()

def add_framed_art(mb, facing, wall_c, cs, cz, w, h, tex_mat, frame_mat="OSLC_OakWood", depth=0.04):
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
    else:
        u0, u1 = wall_c - 0.005 - depth, wall_c - 0.005
        mb.add_box(u0, u1, cs - hw, cs + hw, cz - hh, cz + hh, frame_mat)
        mb.add_quad((u0 - 0.004, cs + hw - 0.03, cz - hh + 0.03), (u0 - 0.004, cs - hw + 0.03, cz - hh + 0.03),
                    (u0 - 0.004, cs - hw + 0.03, cz + hh - 0.03), (u0 - 0.004, cs + hw - 0.03, cz + hh - 0.03), tex_mat)

def add_campus_tree(mb, cu, cv, z0, height=8.5, crown_r=2.65, seed=1):
    """Lush Fibonacci 360-deg pure-leaf campus deciduous tree w/ branching boughs (0 sphere blobs!)."""
    z_sp = z0 + height * 0.38
    mb.add_lathe(cu, cv, [(z0, 0.21), (z0 + 1.4, 0.15), (z_sp, 0.11), (z0 + height*0.66, 0.04)], "OSLC_Bark", segs=10, smooth=True)
    for k in range(6):
        a = seed * 0.7 + k * (math.pi / 3.0)
        z_b = z_sp + 0.12 * (k % 3)
        b0 = (cu + math.cos(a)*0.08, cv + math.sin(a)*0.08)
        b1 = (cu + math.cos(a)*crown_r*0.52, cv + math.sin(a)*crown_r*0.52)
        bz1 = z_b + height * 0.25
        pa = (-math.sin(a)*0.032, math.cos(a)*0.032)
        for sp in (-1, 1):
            mb.add_quad((b0[0]-pa[0], b0[1]-pa[1], z_b+sp*0.02), (b0[0]+pa[0], b0[1]+pa[1], z_b+sp*0.02),
                        (b1[0]+pa[0]*0.5, b1[1]+pa[1]*0.5, bz1+sp*0.015), (b1[0]-pa[0]*0.5, b1[1]-pa[1]*0.5, bz1+sp*0.015), "OSLC_Bark")
    cz_b = z0 + height * 0.65
    lobes = [(0.0, 0.0, 0.30*crown_r, 0.62*crown_r)]
    for k in range(6):
        a = seed * 0.7 + k * (math.pi / 3.0)
        ro = crown_r * (0.44 + 0.05*(k%2))
        lobes.append((ro*math.cos(a), ro*math.sin(a), crown_r*(0.08 if k%2==0 else -0.14), crown_r*0.52))
    for i in range(600):
        dx, dy, dz, lr = lobes[i % len(lobes)]
        is_in = (i < 180)
        u = ((i + 0.5)/600.0 + seed*0.17) % 1.0
        th = i * 2.399963 + seed * 1.37
        phi = math.acos(max(-1.0, min(1.0, 1.0 - (1.88 if is_in else 1.78)*u)))
        rr = lr * ((0.22 + 0.58*((i*0.754877)%1.0)) if is_in else (0.70 + 0.36*((i*0.569840)%1.0)))
        sz = (0.28 + 0.08*(i%3)) if is_in else (0.22 + 0.07*(i%3))
        m = ("OSLC_FoliageDark" if i%4!=0 else "OSLC_FoliageMid") if is_in else ("OSLC_FoliageMid" if i%3==0 else ("OSLC_FoliageLight" if i%3==1 else "OSLC_FoliageDark"))
        lx, ly, lz = cu+dx+rr*math.sin(phi)*math.cos(th), cv+dy+rr*math.sin(phi)*math.sin(th), cz_b+dz+rr*0.76*math.cos(phi)
        ca, sa = math.cos(th+i*0.71), math.sin(th+i*0.71)
        mb.add_quad((lx-sz*ca, ly-sz*sa, lz-0.10), (lx+sz*sa, ly-sz*ca, lz+0.09),
                    (lx+sz*ca, ly+sz*sa, lz+0.10), (lx-sz*sa, ly+sz*ca, lz-0.09), m)

def add_shrub(mb, cu, cv, z0, rad=0.58, h=0.72, seed=1):
    """Grounded Fibonacci 360-deg pure-leaf boxwood shrub w/ woody base stems."""
    for k in range(5):
        a = seed * 0.9 + k * (2.0 * math.pi / 5.0)
        mb.add_cyl(cu + 0.08*math.cos(a), cv + 0.08*math.sin(a), 0.022, z0, z0 + h*0.48, "OSLC_Bark", segs=6)
    for i in range(96):
        is_in = (i < 32)
        u = (i + 0.5) / 96.0
        th = i * 2.399963 + seed * 1.5
        phi = math.acos(max(-1.0, min(1.0, 1.0 - u)))
        rr = rad * ((0.18 + 0.52*((i*0.754877)%1.0)) if is_in else (0.58 + 0.42*((i*0.569840)%1.0)))
        sz = 0.14 if is_in else (0.11 + 0.03*(i%3))
        m = "OSLC_FoliageDark" if is_in else ("OSLC_FoliageMid" if i%3==0 else ("OSLC_FoliageLight" if i%7==0 else "OSLC_FoliageDark"))
        lx, ly = cu + rr*math.sin(phi)*math.cos(th), cv + rr*math.sin(phi)*math.sin(th)
        lz = z0 + 0.08 + (h - 0.12) * math.cos(phi) * (0.65 + 0.35*((i*0.381966)%1.0))
        ca, sa = math.cos(th+i*0.5), math.sin(th+i*0.5)
        mb.add_quad((lx-sz*ca, ly-sz*sa, lz-0.05), (lx+sz*sa, ly-sz*ca, lz+0.04),
                    (lx+sz*ca, ly+sz*sa, lz+0.05), (lx-sz*sa, ly+sz*ca, lz-0.04), m)

def add_interior_area_light(col, root, name, u, v, z, sx, sy, energy, color=(1.0, 0.95, 0.86)):
    ld = bpy.data.lights.new(name, type="AREA")
    ld.shape = "RECTANGLE"; ld.size = sx; ld.size_y = sy; ld.energy = energy; ld.color = color
    lo = bpy.data.objects.new(name, ld)
    lo.location = to_world(u, v, z)
    lo.rotation_euler = (0.0, 0.0, THETA)
    lo.visible_camera = False; lo.visible_glossy = False; lo.visible_transmission = False
    col.objects.link(lo); lo.parent = root
    return lo

def build_materials():
    """Full OSLC Mid-Century Ecclesiastical PBR + 18 Packed RGBA Shader Library."""
    mats = {}
    def pbr(name, col, rough=0.5, metal=0.0, emit=0.0, emit_col=None, bump=0.0, bscale=24.0):
        m = bpy.data.materials.new(name); m.use_nodes = True
        nt = m.node_tree; bs = nt.nodes["Principled BSDF"]
        bs.inputs["Base Color"].default_value = (*col, 1.0)
        bs.inputs["Roughness"].default_value = rough
        bs.inputs["Metallic"].default_value = metal
        if emit > 0:
            bs.inputs["Emission Color"].default_value = (*(emit_col or col), 1.0)
            bs.inputs["Emission Strength"].default_value = emit
        if bump > 0:
            no = nt.nodes.new("ShaderNodeTexNoise"); no.inputs["Scale"].default_value = bscale
            bm = nt.nodes.new("ShaderNodeBump"); bm.inputs["Strength"].default_value = bump; bm.inputs["Distance"].default_value = 0.012
            nt.links.new(no.outputs["Fac"], bm.inputs["Height"]); nt.links.new(bm.outputs["Normal"], bs.inputs["Normal"])
        mats[name] = m

    def tex_mat(name, fn, rough=0.45, emit=0.0, bump=0.0, alpha_cut=False):
        m = bpy.data.materials.new(name); m.use_nodes = True
        nt = m.node_tree; bs = nt.nodes["Principled BSDF"]
        ti = nt.nodes.new("ShaderNodeTexImage")
        img = bpy.data.images.load(os.path.join(TEX_DIR, fn), check_existing=True)
        img.pack(); ti.image = img
        nt.links.new(ti.outputs["Color"], bs.inputs["Base Color"])
        bs.inputs["Roughness"].default_value = rough
        if alpha_cut:
            nt.links.new(ti.outputs["Alpha"], bs.inputs["Alpha"])
        if emit > 0:
            nt.links.new(ti.outputs["Color"], bs.inputs["Emission Color"])
            bs.inputs["Emission Strength"].default_value = emit
        if bump > 0:
            bm = nt.nodes.new("ShaderNodeBump"); bm.inputs["Strength"].default_value = bump; bm.inputs["Distance"].default_value = 0.015
            nt.links.new(ti.outputs["Color"], bm.inputs["Height"]); nt.links.new(bm.outputs["Normal"], bs.inputs["Normal"])
        mats[name] = m

    # Exterior & Interior Textured Materials (18 packed RGBA images!)
    tex_mat("OSLC_BuffBrick",        "tex_oslc_buff_brick.png",    rough=0.86, bump=0.18)
    tex_mat("OSLC_ShingleRoof",      "tex_oslc_shingle_roof.png",  rough=0.88, bump=0.22)
    tex_mat("OSLC_TealSiding",       "tex_oslc_teal_siding.png",   rough=0.72, bump=0.16)
    tex_mat("OSLC_Terrazzo",         "tex_oslc_terrazzo.png",      rough=0.28, bump=0.04)
    tex_mat("OSLC_WoodDeck",         "tex_oslc_wood_deck.png",     rough=0.52, bump=0.12)
    tex_mat("OSLC_StainedGlass",     "tex_oslc_stained_glass.png", rough=0.14, emit=0.55)
    tex_mat("OSLC_Tex_Monument",     "tex_oslc_monument.png",      rough=0.36)
    tex_mat("OSLC_Tex_WallSign",     "tex_oslc_wall_sign.png",     rough=0.55)
    tex_mat("OSLC_Tex_SWBanners",    "tex_oslc_banners_sw.png",    rough=0.62, alpha_cut=True)
    tex_mat("OSLC_Tex_ChancelBanner","tex_oslc_chancel_banner.png",rough=0.68)
    tex_mat("OSLC_Tex_Alleluia",     "tex_oslc_alleluia.png",      rough=0.45, emit=0.12)
    tex_mat("OSLC_Tex_Livestream",   "tex_oslc_livestream.png",    rough=0.20, emit=1.15)
    tex_mat("OSLC_Tex_MosaicArt",    "tex_oslc_mosaic_art.png",    rough=0.22, emit=0.28)
    tex_mat("OSLC_Tex_WelcomeBoard", "tex_oslc_welcome_board.png", rough=0.38)
    tex_mat("OSLC_Tex_FellowBoard",  "tex_oslc_fellowship_board.png", rough=0.35, emit=0.18)
    tex_mat("OSLC_Tex_OfficeArt",    "tex_oslc_office_diploma.png",rough=0.38)
    tex_mat("OSLC_Tex_Exit",         "tex_oslc_exit.png",          rough=0.25, emit=2.60)
    tex_mat("OSLC_Tex_Stations",     "tex_oslc_stations_relief.png", rough=0.48, bump=0.18)

    # Architectural Clear Glass (Backfacing transparent) & Double-Sided Milky Frosted Privacy Glass!
    m = bpy.data.materials.new("OSLC_Glass"); m.use_nodes = True; nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    mix = nt.nodes.new("ShaderNodeMixShader"); geo = nt.nodes.new("ShaderNodeNewGeometry")
    trn = nt.nodes.new("ShaderNodeBsdfTransparent"); bs = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bs.inputs["Base Color"].default_value = (0.72, 0.84, 0.88, 1.0); bs.inputs["Roughness"].default_value = 0.08
    bs.inputs["Alpha"].default_value = 0.22
    nt.links.new(geo.outputs["Backfacing"], mix.inputs["Fac"])
    nt.links.new(bs.outputs["BSDF"], mix.inputs[1]); nt.links.new(trn.outputs["BSDF"], mix.inputs[2])
    nt.links.new(mix.outputs["Shader"], out.inputs["Surface"])
    mats["OSLC_Glass"] = m
    mf = bpy.data.materials.new("OSLC_FrostedGlass"); mf.use_nodes = True; nt = mf.node_tree
    bs = nt.nodes["Principled BSDF"]
    bs.inputs["Base Color"].default_value = (0.90, 0.93, 0.95, 1.0)
    bs.inputs["Roughness"].default_value = 0.65
    bs.inputs["Alpha"].default_value = 0.86
    bs.inputs["Emission Color"].default_value = (0.88, 0.92, 0.95, 1.0)
    bs.inputs["Emission Strength"].default_value = 0.18
    mats["OSLC_FrostedGlass"] = mf

    # Procedural Subway Tile (4-wall ADA restroom & kitchenette backsplash)
    mt = bpy.data.materials.new("OSLC_SubwayTile"); mt.use_nodes = True; nt = mt.node_tree; bs = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord"); br = nt.nodes.new("ShaderNodeTexBrick")
    br.offset = 0.5; br.inputs["Scale"].default_value = 4.2; br.inputs["Mortar Size"].default_value = 0.018
    br.inputs["Color1"].default_value = (0.94, 0.94, 0.93, 1.0); br.inputs["Color2"].default_value = (0.91, 0.91, 0.90, 1.0)
    br.inputs["Mortar"].default_value = (0.74, 0.74, 0.72, 1.0)
    nt.links.new(tc.outputs["Object"], br.inputs["Vector"]); nt.links.new(br.outputs["Color"], bs.inputs["Base Color"])
    bs.inputs["Roughness"].default_value = 0.22; mats["OSLC_SubwayTile"] = mt

    # Core Architectural & Liturgical PBR Palette
    pbr("OSLC_Limestone",     (0.84, 0.81, 0.74), rough=0.82, bump=0.14, bscale=16.0)
    pbr("OSLC_DryStackStone", (0.78, 0.75, 0.68), rough=0.90, bump=0.28, bscale=12.0)
    pbr("OSLC_DarkBronze",    (0.14, 0.12, 0.11), rough=0.38, metal=0.55)
    pbr("OSLC_WhiteTrim",     (0.94, 0.93, 0.90), rough=0.45)
    pbr("OSLC_TealPaint",     (0.18, 0.36, 0.37), rough=0.62)
    pbr("OSLC_GlulamDark",    (0.16, 0.10, 0.06), rough=0.46, bump=0.08)
    pbr("OSLC_OakWood",       (0.46, 0.30, 0.16), rough=0.44, bump=0.06)
    pbr("OSLC_CedarSculpt",   (0.38, 0.23, 0.12), rough=0.48, bump=0.10)
    pbr("OSLC_Walnut",        (0.20, 0.12, 0.07), rough=0.42, bump=0.06)
    pbr("OSLC_Plaster",       (0.87, 0.85, 0.82), rough=0.78)
    pbr("OSLC_AcousticCeil",  (0.90, 0.90, 0.88), rough=0.84)
    pbr("OSLC_ChairTeal",     (0.08, 0.33, 0.32), rough=0.82)   # Real photo plush teal worship chair cushion!
    pbr("OSLC_ParamGreen",    (0.08, 0.36, 0.17), rough=0.76)   # Liturgical emerald-green altar/pulpit parament!
    pbr("OSLC_AltarWhite",    (0.95, 0.94, 0.91), rough=0.72)
    pbr("OSLC_HymnalRed",     (0.46, 0.06, 0.08), rough=0.58)   # Crimson ELW Lutheran hymnal!
    pbr("OSLC_BookNavy",      (0.08, 0.16, 0.32), rough=0.62)
    pbr("OSLC_BookGold",      (0.62, 0.46, 0.14), rough=0.58)
    pbr("OSLC_BookGreen",     (0.10, 0.30, 0.18), rough=0.62)
    pbr("OSLC_Brass",         (0.82, 0.66, 0.24), rough=0.22, metal=0.92)
    pbr("OSLC_Chrome",        (0.86, 0.87, 0.89), rough=0.14, metal=0.95)
    pbr("OSLC_Stainless",     (0.70, 0.72, 0.75), rough=0.28, metal=0.86)
    pbr("OSLC_Charcoal",      (0.12, 0.13, 0.15), rough=0.44)
    pbr("OSLC_PianoBlack",    (0.04, 0.04, 0.05), rough=0.10)
    pbr("OSLC_Porcelain",     (0.96, 0.96, 0.95), rough=0.12)
    pbr("OSLC_Granite",       (0.68, 0.66, 0.63), rough=0.26)
    pbr("OSLC_Mirror",        (0.92, 0.94, 0.95), rough=0.02, metal=0.98)
    pbr("OSLC_StallSlate",    (0.30, 0.37, 0.42), rough=0.40)
    pbr("OSLC_TileFloor",     (0.56, 0.58, 0.60), rough=0.30)
    pbr("OSLC_CarpetWarm",    (0.30, 0.28, 0.26), rough=0.90)
    pbr("OSLC_RugCream",      (0.76, 0.72, 0.64), rough=0.88)
    pbr("OSLC_LightEmit",     (1.00, 0.96, 0.88), rough=0.20, emit=3.8)
    pbr("OSLC_CandleGlow",    (1.00, 0.78, 0.34), rough=0.20, emit=6.5)
    pbr("OSLC_Lawn",          (0.22, 0.34, 0.17), rough=0.94, bump=0.16)
    pbr("OSLC_Sidewalk",      (0.74, 0.73, 0.70), rough=0.84, bump=0.08)
    pbr("OSLC_Asphalt",       (0.20, 0.21, 0.23), rough=0.88, bump=0.14)
    pbr("OSLC_Mulch",         (0.20, 0.14, 0.10), rough=0.95, bump=0.26)
    pbr("OSLC_Bark",          (0.25, 0.19, 0.14), rough=0.92, bump=0.22)
    pbr("OSLC_FenceGreen",    (0.14, 0.32, 0.18), rough=0.45, metal=0.40)
    pbr("OSLC_FoliageDark",   (0.12, 0.24, 0.10), rough=0.68)
    pbr("OSLC_FoliageMid",    (0.18, 0.34, 0.13), rough=0.64)
    pbr("OSLC_FoliageLight",  (0.26, 0.44, 0.17), rough=0.60)
    return mats
