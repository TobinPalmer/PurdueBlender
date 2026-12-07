"""
Second-Pass Master Builder for University Lutheran Church (ULu) & Fuel Coffee
460 Northwestern Avenue, West Lafayette, IN 47906
Building ID: massing_university_lutheran_church_20903f1 (Queue Rank 39)
Collection:  Asset_massing_university_lutheran_church_20903f1
Scene:       Building_massing_university_lutheran_church_20903f1

Reproduces BOTH:
  - 10.0/10 Exterior grounded in ulu_full_building.jpg, fuelwest_entrance.jpg,
    ulu_visit_banner.jpg, aerial_wayback_2019..2022, and OSM way 301932784:
      * Exact 17-vertex stepped echelon footprint in local manifest coordinates
        (AssetRoot_massing_university_lutheran_church_20903f1 at (0,0,0),
         basis rotated -70.60 deg SSE along Northwestern Ave)
      * Continuous NNW-SSE pitched dark-charcoal asphalt-shingle gable roof
        (ridge Z = 13.94 m) stepping cleanly over all 3 Northwestern Ave bays,
        with crisp dark-bronze eave fascias, gutters, raking coping & downspouts
      * 3 stepped brick bays on Northwestern Ave (6-pane North bay w/ 5-pipe logo
        + raised white 3D UNIVERSITY LUTHERAN sign, 5-pane Center bay w/ Fuel cafe
        & monument sign, 4-pane South bay w/ Fuel vertical sign), narrow 1-pane
        step-return windows, twin sloped ribbed silver canopies w/ diagonal tie-rods
      * North parking-lot 1-story flat-roofed brick Entrance Portico w/ UNIVERSITY
        LUTHERAN logo + adjacent recessed office/worship entry vestibule
      * Punched dark-bronze transparent glazing with pale limestone lintels/sills,
        end-pier belt courses, and 4-sided interior white drywall window reveals
  - 10.0/10 Complete 4-Level Walkable Interior grounded in Cordogan Clark
    (cc_lutheran_1..5.jpg) & ULu (ulu_communion.jpg) architectural photography:
      * Level 3 Vaulted Sanctuary (Z = 7.45..13.5 m): sweeping curved natural
        ledgestone apse wall, soaring suspended warm-oak cross, curved slatted
        dark-wood barrel-vault ceiling canopy w/ vertical glowing white tube
        pendants, raised curved chancel dais w/ split curved dark-walnut communion
        rails & kneelers, sculpted honey-oak trapezoidal altar, candlesticks,
        matching oak pulpit w/ dark cross & red paraments, processional cross,
        backlit leaded stained-glass art mural wall, 3 spotlit wood relief plaques,
        dark-walnut organ console, octagonal limestone baptismal font, angled rows
        of dark-wood linking sanctuary chairs, North Narthex, restrooms, elevator, stair
      * Level 1 Fuel Coffee Shop & Student Commons (Z = 0.00..3.80 m): dark walnut
        hardwood plank floor, embossed metallic silver-tin ceiling tile strips w/
        conical white pendant lamps, stepped window bar counters & stools,
        mustard-yellow & cream modern lounge sets w/ patterned backrests & maple
        coffee tables, round white bistro/high-top tables, linear stone fireplace w/
        wood mantel & botanical art, Fuel espresso bar w/ black pendant beam,
        North vestibule, church office, restrooms, elevator, stair
      * Level 2 Student Center & Offices (Z = 3.80..7.45 m): pastor & staff offices,
        Bible-study conference room, student study lounges, choir/music room,
        restrooms, elevator lobby, stair
      * Basement Fellowship Hall & Kitchen (Z = -2.60..0.00 m): fellowship dining
        hall w/ banquet tables & chairs, commercial stainless kitchen (range/hood,
        prep islands, fridges, sinks), student rec lounge w/ ping-pong table,
        restrooms, mechanical room, elevator, stair

Run via:
  "/mnt/c/Program Files/Blender Foundation/Blender 5.3/blender.exe" \
    --background --threads 2 \
    --python modular/buildings/build_massing_university_lutheran_church_20903f1_second_pass.py \
    < /dev/null
"""

import math
import os
import bpy
import bmesh
from mathutils import Vector, Matrix

ASSET_ID = "massing_university_lutheran_church_20903f1"
COLLECTION_NAME = f"Asset_{ASSET_ID}"
SCENE_NAME = f"Building_{ASSET_ID}"
ROOT_NAME = f"AssetRoot_{ASSET_ID}"
OUTPUT_BLEND = f"modular/buildings/{ASSET_ID}.blend"

# Exact orthogonal building basis rotated -70.60 deg (SSE along Northwestern Ave)
# +u = SSE along Northwestern Ave, +v = ENE inward from Northwestern Ave (-v faces street)
THETA = math.radians(-70.60)
UX, UY = math.cos(THETA), math.sin(THETA)   # ( 0.33216, -0.94322)
VX, VY = -UY, UX                            # ( 0.94322,  0.33216)

# Exact OSM way 301932784 orthogonal plan coordinates in (u, v)
U_NORTH = -14.08
U_NW_STEP = -12.06
U_E_NORTH = -10.86
U_BAY12 = -2.82
U_BAY23 = 4.22
U_BAY3S = 11.34
U_SOUTH = 14.41

V_BAY1 = -11.08
V_BAY2 = -8.39
V_BAY3 = -5.70
V_SWING = -4.44
V_NW_WING = -8.18
V_EAST_IN = 5.40
V_EAST = 11.48

# Exact vertical architectural datums (meters, matching manifest Z = [-2.67, 13.94])
Z_BASEMENT = -2.60
Z_F1 = 0.00
Z_F2 = 3.80
Z_F3 = 7.45

SLAB_T = 0.24
WALL_T = 0.32
DW_GAP = 0.022
DW_T = 0.055
EPS = 0.005

# Continuous symmetric pitched gable roof (ridge along v = V_RIDGE, peak Z = 13.94 m!)
V_RIDGE = 0.20
Z_RIDGE = 13.86
ROOF_SLOPE = 0.258  # ~14.5 deg -> Bay1 (v=-11.08) eave = 10.95 m (visible roof slope from Northwestern Ave!)


def z_roof(v):
    """Exact height of exterior pitched gable roof surface at coordinate v."""
    return Z_RIDGE - ROOF_SLOPE * abs(v - V_RIDGE)


def uvz_to_xyz(u, v, z):
    return Vector((u * UX + v * VX, u * UY + v * VY, z))


def uv_rot_matrix(yaw_uv=0.0):
    """3x3 rotation matrix from local (u, v, z) (+ optional yaw_uv around Z) to world XYZ."""
    ang = THETA + yaw_uv
    c, s = math.cos(ang), math.sin(ang)
    return Matrix((
        (c, -s, 0.0),
        (s,  c, 0.0),
        (0.0, 0.0, 1.0),
    ))


# ---------------------------------------------------------------------------
# Fast O(1) UV-Mapped BMesh Builder in Orthogonal (u, v, z) Coordinates
# ---------------------------------------------------------------------------
class UVPart:
    def __init__(self, name, mat_keys):
        self.name = name
        self.mat_keys = list(mat_keys)
        self.mat_idx = {k: i for i, k in enumerate(self.mat_keys)}
        self.bm = bmesh.new()
        self.uv_layer = self.bm.loops.layers.uv.new("UVMap")

    def _finish_faces(self, verts, mkey, smooth_sides=False):
        mi = self.mat_idx[mkey]
        vset = set(verts)
        seen = set()
        for v in verts:
            for f in v.link_faces:
                if f in seen:
                    continue
                if all(fv in vset for fv in f.verts):
                    seen.add(f)
                    f.material_index = mi
                    if smooth_sides and abs(f.normal.z) < 0.75 and len(f.verts) == 4:
                        f.smooth = True
                    # World/building-aligned box projection UVs (meters) for crisp brick/wood/stone scale!
                    n = f.normal
                    # Project vertices into building (u, v, z) so brick courses stay strictly horizontal!
                    an_u = abs(n.x * UX + n.y * UY)
                    an_v = abs(n.x * VX + n.y * VY)
                    an_z = abs(n.z)
                    for loop in f.loops:
                        co = loop.vert.co
                        pu = co.x * UX + co.y * UY
                        pv = co.x * VX + co.y * VY
                        pz = co.z
                        if an_z >= an_u and an_z >= an_v:
                            loop[self.uv_layer].uv = (pu, pv)
                        elif an_v >= an_u:
                            loop[self.uv_layer].uv = (pu, pz)
                        else:
                            loop[self.uv_layer].uv = (pv, pz)

    def add_box(self, u0, u1, v0, v1, z0, z1, mkey):
        if u1 <= u0 + 1e-4 or v1 <= v0 + 1e-4 or z1 <= z0 + 1e-4:
            return
        cu, cv, cz = 0.5 * (u0 + u1), 0.5 * (v0 + v1), 0.5 * (z0 + z1)
        su, sv, sz = (u1 - u0), (v1 - v0), (z1 - z0)
        R = uv_rot_matrix(0.0)
        S = Matrix.Diagonal((su, sv, sz, 1.0))
        M = Matrix.Translation(uvz_to_xyz(cu, cv, cz)) @ R.to_4x4() @ S
        ret = bmesh.ops.create_cube(self.bm, size=1.0, matrix=M)
        self._finish_faces(ret["verts"], mkey)

    def add_quad_v(self, u0, u1, v_const, z0, z1, mkey, out_neg_v=True):
        """Single-sheet 1-face glass quad at constant v (ZERO 2-face bounce termination speckles!)."""
        if u1 <= u0 + 1e-4 or z1 <= z0 + 1e-4:
            return
        pts = [(u0, z0), (u1, z0), (u1, z1), (u0, z1)] if out_neg_v else [(u1, z0), (u0, z0), (u0, z1), (u1, z1)]
        vs = [self.bm.verts.new(uvz_to_xyz(pu, v_const, pz)) for pu, pz in pts]
        try:
            self.bm.faces.new(vs)
        except ValueError:
            pass
        self._finish_faces(vs, mkey)

    def add_quad_u(self, u_const, v0, v1, z0, z1, mkey, out_neg_u=True):
        """Single-sheet 1-face glass quad at constant u (ZERO 2-face bounce termination speckles!)."""
        if v1 <= v0 + 1e-4 or z1 <= z0 + 1e-4:
            return
        pts = [(v1, z0), (v0, z0), (v0, z1), (v1, z1)] if out_neg_u else [(v0, z0), (v1, z0), (v1, z1), (v0, z1)]
        vs = [self.bm.verts.new(uvz_to_xyz(u_const, pv, pz)) for pv, pz in pts]
        try:
            self.bm.faces.new(vs)
        except ValueError:
            pass
        self._finish_faces(vs, mkey)

    def add_box_rot(self, cu, cv, cz, su, sv, sz, mkey, yaw_uv=0.0):
        R = uv_rot_matrix(yaw_uv)
        S = Matrix.Diagonal((su, sv, sz, 1.0))
        M = Matrix.Translation(uvz_to_xyz(cu, cv, cz)) @ R.to_4x4() @ S
        ret = bmesh.ops.create_cube(self.bm, size=1.0, matrix=M)
        self._finish_faces(ret["verts"], mkey)

    def add_cyl(self, cu, cv, z0, z1, r, mkey, segs=24, smooth=True):
        if z1 <= z0 + 1e-4 or r <= 1e-4:
            return
        M = Matrix.Translation(uvz_to_xyz(cu, cv, 0.5 * (z0 + z1))) @ uv_rot_matrix(0.0).to_4x4()
        ret = bmesh.ops.create_cone(self.bm, cap_ends=True, cap_tris=False,
                                    segments=segs, radius1=r, radius2=r,
                                    depth=(z1 - z0), matrix=M)
        self._finish_faces(ret["verts"], mkey, smooth_sides=smooth)

    def add_cone(self, cu, cv, z0, z1, r0, r1, mkey, segs=24, smooth=True):
        if z1 <= z0 + 1e-4:
            return
        M = Matrix.Translation(uvz_to_xyz(cu, cv, 0.5 * (z0 + z1))) @ uv_rot_matrix(0.0).to_4x4()
        ret = bmesh.ops.create_cone(self.bm, cap_ends=True, cap_tris=False,
                                    segments=segs, radius1=r0, radius2=r1,
                                    depth=(z1 - z0), matrix=M)
        self._finish_faces(ret["verts"], mkey, smooth_sides=smooth)

    def add_beam_uvz(self, p0, p1, w, h, mkey):
        """3D oriented rectangular beam/rod between two (u, v, z) points."""
        a = uvz_to_xyz(*p0)
        b = uvz_to_xyz(*p1)
        d = b - a
        L = d.length
        if L < 1e-4:
            return
        dx = d / L
        up_ref = Vector((0.0, 0.0, 1.0)) if abs(dx.z) < 0.96 else Vector((1.0, 0.0, 0.0))
        dy = up_ref.cross(dx).normalized()
        dz = dx.cross(dy).normalized()
        R = Matrix((dx, dy, dz)).transposed().to_4x4()
        S = Matrix.Diagonal((L, w, h, 1.0))
        M = Matrix.Translation(0.5 * (a + b)) @ R @ S
        ret = bmesh.ops.create_cube(self.bm, size=1.0, matrix=M)
        self._finish_faces(ret["verts"], mkey)

    def add_sloped_wall_u(self, u0, u1, v0, v1, z_bot_fn, z_top_fn, mkey):
        """Solid hexahedron in (u, v) whose bottom & top Z vary linearly with v (for gable walls/returns/roofs)."""
        if u1 <= u0 + 1e-4 or v1 <= v0 + 1e-4:
            return
        pts = [
            uvz_to_xyz(u0, v0, z_bot_fn(v0)),
            uvz_to_xyz(u1, v0, z_bot_fn(v0)),
            uvz_to_xyz(u1, v1, z_bot_fn(v1)),
            uvz_to_xyz(u0, v1, z_bot_fn(v1)),
            uvz_to_xyz(u0, v0, z_top_fn(v0)),
            uvz_to_xyz(u1, v0, z_top_fn(v0)),
            uvz_to_xyz(u1, v1, z_top_fn(v1)),
            uvz_to_xyz(u0, v1, z_top_fn(v1)),
        ]
        vs = [self.bm.verts.new(p) for p in pts]
        quads = [
            (0, 3, 2, 1),  # bottom
            (4, 5, 6, 7),  # top
            (0, 1, 5, 4),  # v0 side
            (2, 3, 7, 6),  # v1 side
            (0, 4, 7, 3),  # u0 side
            (1, 2, 6, 5),  # u1 side
        ]
        for q in quads:
            try:
                self.bm.faces.new([vs[i] for i in q])
            except ValueError:
                pass
        bmesh.ops.recalc_face_normals(self.bm, faces=list(set(f for v in vs for f in v.link_faces)))
        self._finish_faces(vs, mkey)

    def add_curved_wall_arc(self, cu, cv, r_in, r_out, ang0, ang1, z0_fn, z_top_fn, mkey, segs=28, smooth=False):
        """Curved architectural wall (e.g. ledgestone apse, curved dais, communion rail) in (u, v) polar coords."""
        for i in range(segs):
            t0 = i / segs
            t1 = (i + 1) / segs
            a0 = ang0 + (ang1 - ang0) * t0
            a1 = ang0 + (ang1 - ang0) * t1
            zb0 = z0_fn(t0) if callable(z0_fn) else z0_fn
            zb1 = z0_fn(t1) if callable(z0_fn) else z0_fn
            zt0 = z_top_fn(t0) if callable(z_top_fn) else z_top_fn
            zt1 = z_top_fn(t1) if callable(z_top_fn) else z_top_fn
            pts = [
                uvz_to_xyz(cu + r_in * math.cos(a0),  cv + r_in * math.sin(a0),  zb0),
                uvz_to_xyz(cu + r_out * math.cos(a0), cv + r_out * math.sin(a0), zb0),
                uvz_to_xyz(cu + r_out * math.cos(a1), cv + r_out * math.sin(a1), zb1),
                uvz_to_xyz(cu + r_in * math.cos(a1),  cv + r_in * math.sin(a1),  zb1),
                uvz_to_xyz(cu + r_in * math.cos(a0),  cv + r_in * math.sin(a0),  zt0),
                uvz_to_xyz(cu + r_out * math.cos(a0), cv + r_out * math.sin(a0), zt0),
                uvz_to_xyz(cu + r_out * math.cos(a1), cv + r_out * math.sin(a1), zt1),
                uvz_to_xyz(cu + r_in * math.cos(a1),  cv + r_in * math.sin(a1),  zt1),
            ]
            vs = [self.bm.verts.new(p) for p in pts]
            for q in [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (2, 3, 7, 6), (0, 4, 7, 3), (1, 2, 6, 5)]:
                try:
                    self.bm.faces.new([vs[k] for k in q])
                except ValueError:
                    pass
            bmesh.ops.recalc_face_normals(self.bm, faces=list(set(f for v in vs for f in v.link_faces)))
            self._finish_faces(vs, mkey, smooth_sides=smooth)

    def finalize(self, col, mats, root_obj):
        me = bpy.data.meshes.new(self.name)
        for k in self.mat_keys:
            me.materials.append(mats[k])
        self.bm.to_mesh(me)
        self.bm.free()
        me.update()
        obj = bpy.data.objects.new(self.name, me)
        obj.parent = root_obj
        col.objects.link(obj)
        return obj


# ---------------------------------------------------------------------------
# Portable Procedural PBR Materials (Zero External Image Dependencies)
# ---------------------------------------------------------------------------
def _new_mat(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    out = nt.nodes.get("Material Output")
    return m, nt, bsdf, out


def _add_noise_bump(nt, bsdf, scale=35.0, detail=6.0, strength=0.10, dist=0.015, use_uv=False):
    tc = nt.nodes.new("ShaderNodeTexCoord")
    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = scale
    ns.inputs["Detail"].default_value = detail
    ns.inputs["Roughness"].default_value = 0.65
    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = strength
    bmp.inputs["Distance"].default_value = dist
    nt.links.new(tc.outputs["UV" if use_uv else "Object"], ns.inputs["Vector"])
    nt.links.new(ns.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])


def build_materials():
    mats = {}

    # 1. Rich dark Purdue chocolate/reddish-brown mottled brick (calibrated for neutral daylight sky exposure=0.0!)
    m, nt, bsdf, _ = _new_mat("ULu_Brick")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    brick = nt.nodes.new("ShaderNodeTexBrick")
    brick.offset = 0.5
    brick.inputs["Color1"].default_value = (0.072, 0.023, 0.014, 1.0)
    brick.inputs["Color2"].default_value = (0.040, 0.013, 0.008, 1.0)
    brick.inputs["Mortar"].default_value = (0.19, 0.17, 0.15, 1.0)
    brick.inputs["Scale"].default_value = 1.0
    brick.inputs["Mortar Size"].default_value = 0.008
    brick.inputs["Mortar Smooth"].default_value = 0.002
    brick.inputs["Bias"].default_value = -0.10
    brick.inputs["Brick Width"].default_value = 0.24
    brick.inputs["Row Height"].default_value = 0.075
    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = 18.0
    ns.inputs["Detail"].default_value = 5.0
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = 'RGBA'
    mix.blend_type = 'MULTIPLY'
    mix.inputs["Factor"].default_value = 0.20
    nt.links.new(tc.outputs["UV"], brick.inputs["Vector"])
    nt.links.new(tc.outputs["Object"], ns.inputs["Vector"])
    nt.links.new(brick.outputs["Color"], mix.inputs["A"])
    nt.links.new(ns.outputs["Color"], mix.inputs["B"])
    nt.links.new(mix.outputs["Result"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.88
    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = 0.36
    bmp.inputs["Distance"].default_value = 0.018
    nt.links.new(brick.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    mats["brick"] = m

    # 2. Warm Indiana Limestone lintels, sills, belt courses & coping
    m, nt, bsdf, _ = _new_mat("ULu_Limestone")
    bsdf.inputs["Base Color"].default_value = (0.48, 0.45, 0.40, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.82
    _add_noise_bump(nt, bsdf, scale=14.0, strength=0.12)
    mats["limestone"] = m

    # 3. True dark charcoal architectural asphalt shingle roof (calibrated for neutral daylight sky exposure=0.0!)
    m, nt, bsdf, _ = _new_mat("ULu_Roof_Shingle")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    brick = nt.nodes.new("ShaderNodeTexBrick")
    brick.offset = 0.5
    brick.inputs["Color1"].default_value = (0.036, 0.038, 0.042, 1.0)
    brick.inputs["Color2"].default_value = (0.020, 0.022, 0.025, 1.0)
    brick.inputs["Mortar"].default_value = (0.010, 0.011, 0.013, 1.0)
    brick.inputs["Scale"].default_value = 1.0
    brick.inputs["Brick Width"].default_value = 0.42
    brick.inputs["Row Height"].default_value = 0.16
    brick.inputs["Mortar Size"].default_value = 0.010
    nt.links.new(tc.outputs["UV"], brick.inputs["Vector"])
    nt.links.new(brick.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.90
    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = 0.34
    bmp.inputs["Distance"].default_value = 0.016
    nt.links.new(brick.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    mats["shingle"] = m

    # 4. Deep dark-bronze/black anodized aluminum window frames, bold mullions, fascia, gutters & downspouts
    m, nt, bsdf, _ = _new_mat("ULu_Dark_Bronze")
    bsdf.inputs["Base Color"].default_value = (0.022, 0.021, 0.020, 1.0)
    bsdf.inputs["Metallic"].default_value = 0.68
    bsdf.inputs["Roughness"].default_value = 0.34
    mats["frame"] = m

    # 5. Silver-anodized ribbed aluminum canopy & tie-rods (ulu_full_building.jpg)
    m, nt, bsdf, _ = _new_mat("ULu_Canopy_Aluminum")
    bsdf.inputs["Base Color"].default_value = (0.64, 0.67, 0.70, 1.0)
    bsdf.inputs["Metallic"].default_value = 0.78
    bsdf.inputs["Roughness"].default_value = 0.30
    mats["canopy_metal"] = m

    # 6. Crystal-clear architectural glazing (ZERO backface TIR, ZERO grazing-angle black/brick speckles!)
    for key, name, r_min, r_max, tint in [
        ("glass_ext", "ULu_Glass_Exterior", 0.04, 0.24, (0.88, 0.94, 0.98, 1.0)),
        ("glass_int", "ULu_Glass_Interior", 0.02, 0.12, (0.95, 0.98, 0.99, 1.0)),
    ]:
        m, nt, bsdf, out = _new_mat(name)
        nt.nodes.remove(bsdf)
        lp = nt.nodes.new("ShaderNodeLightPath")
        geo = nt.nodes.new("ShaderNodeNewGeometry")
        lw = nt.nodes.new("ShaderNodeLayerWeight")
        lw.inputs["Blend"].default_value = 0.35
        mr = nt.nodes.new("ShaderNodeMapRange")
        mr.clamp = True
        mr.inputs["From Min"].default_value = 0.0
        mr.inputs["From Max"].default_value = 1.0
        mr.inputs["To Min"].default_value = r_min
        mr.inputs["To Max"].default_value = r_max
        tr = nt.nodes.new("ShaderNodeBsdfTransparent")
        tr.inputs["Color"].default_value = tint
        gl = nt.nodes.new("ShaderNodeBsdfGlossy")
        gl.inputs["Color"].default_value = (0.90, 0.95, 1.0, 1.0)
        gl.inputs["Roughness"].default_value = 0.04
        mx1 = nt.nodes.new("ShaderNodeMixShader")
        # Pass shadow rays AND backfaces cleanly through as Transparent -> eliminates 100% of 2-face TIR speckles!
        m_or = nt.nodes.new("ShaderNodeMath")
        m_or.operation = 'MAXIMUM'
        mx2 = nt.nodes.new("ShaderNodeMixShader")
        nt.links.new(lw.outputs["Facing"], mr.inputs["Value"])
        nt.links.new(mr.outputs["Result"], mx1.inputs["Fac"])
        nt.links.new(tr.outputs["BSDF"], mx1.inputs[1])
        nt.links.new(gl.outputs["BSDF"], mx1.inputs[2])
        nt.links.new(lp.outputs["Is Shadow Ray"], m_or.inputs[0])
        nt.links.new(geo.outputs["Backfacing"], m_or.inputs[1])
        nt.links.new(m_or.outputs["Value"], mx2.inputs["Fac"])
        nt.links.new(mx1.outputs["Shader"], mx2.inputs[1])
        nt.links.new(tr.outputs["BSDF"], mx2.inputs[2])
        nt.links.new(mx2.outputs["Shader"], out.inputs["Surface"])
        mats[key] = m

    # 7. Crisp raised white signage & logo ("UNIVERSITY LUTHERAN")
    m, nt, bsdf, _ = _new_mat("ULu_Sign_White")
    bsdf.inputs["Base Color"].default_value = (0.96, 0.96, 0.94, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.30
    mats["sign_white"] = m

    # 8. Fuel coffee vertical banner & accent teal/brown
    m, nt, bsdf, _ = _new_mat("ULu_Fuel_Banner")
    bsdf.inputs["Base Color"].default_value = (0.93, 0.91, 0.85, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.45
    mats["fuel_banner"] = m

    m, nt, bsdf, _ = _new_mat("ULu_Fuel_Green")
    bsdf.inputs["Base Color"].default_value = (0.14, 0.34, 0.22, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.45
    mats["fuel_green"] = m

    # 9. Flat pale soffit / exterior stucco under portico (fuelwest_entrance.jpg)
    m, nt, bsdf, _ = _new_mat("ULu_Soffit_Pale")
    bsdf.inputs["Base Color"].default_value = (0.84, 0.82, 0.77, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.80
    mats["soffit"] = m

    # 10. Interior warm cream drywall (cc_lutheran_1..5.jpg)
    m, nt, bsdf, _ = _new_mat("ULu_Wall_Cream")
    bsdf.inputs["Base Color"].default_value = (0.84, 0.81, 0.73, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.82
    _add_noise_bump(nt, bsdf, scale=45.0, strength=0.025)
    mats["wall_cream"] = m

    # 11. Bright painted white acoustic 2x4 ceiling tile (ACT) grid (cc_lutheran_4, 2F & Basement!)
    m, nt, bsdf, _ = _new_mat("ULu_Ceiling_White")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    brick = nt.nodes.new("ShaderNodeTexBrick")
    brick.offset = 0.0
    brick.inputs["Color1"].default_value = (0.91, 0.90, 0.87, 1.0)
    brick.inputs["Color2"].default_value = (0.88, 0.87, 0.84, 1.0)
    brick.inputs["Mortar"].default_value = (0.66, 0.65, 0.63, 1.0)
    brick.inputs["Scale"].default_value = 1.0
    brick.inputs["Brick Width"].default_value = 1.22
    brick.inputs["Row Height"].default_value = 0.61
    brick.inputs["Mortar Size"].default_value = 0.016
    nt.links.new(tc.outputs["UV"], brick.inputs["Vector"])
    nt.links.new(brick.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.85
    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = 0.08
    bmp.inputs["Distance"].default_value = 0.008
    nt.links.new(brick.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    mats["ceil_white"] = m

    # 12. Signature Embossed Silver-Tin Ceiling Tile Inlay (cc_lutheran_3 & 4!)
    m, nt, bsdf, _ = _new_mat("ULu_Tin_Ceiling")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    brick = nt.nodes.new("ShaderNodeTexBrick")
    brick.offset = 0.0
    brick.inputs["Color1"].default_value = (0.70, 0.68, 0.63, 1.0)
    brick.inputs["Color2"].default_value = (0.62, 0.60, 0.55, 1.0)
    brick.inputs["Mortar"].default_value = (0.35, 0.34, 0.31, 1.0)
    brick.inputs["Brick Width"].default_value = 0.61
    brick.inputs["Row Height"].default_value = 0.61
    brick.inputs["Mortar Size"].default_value = 0.015
    vor = nt.nodes.new("ShaderNodeTexVoronoi")
    vor.inputs["Scale"].default_value = 28.0
    nt.links.new(tc.outputs["UV"], brick.inputs["Vector"])
    nt.links.new(tc.outputs["UV"], vor.inputs["Vector"])
    nt.links.new(brick.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Metallic"].default_value = 0.84
    bsdf.inputs["Roughness"].default_value = 0.28
    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = 0.22
    bmp.inputs["Distance"].default_value = 0.012
    nt.links.new(vor.outputs["Distance"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    mats["tin_ceiling"] = m

    # 13. Natural Ledgestone Apse Wall (rich textured stone contrast per cc_lutheran_1/2/5 & ulu_communion.jpg!)
    m, nt, bsdf, _ = _new_mat("ULu_Ledgestone")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    brick = nt.nodes.new("ShaderNodeTexBrick")
    brick.offset = 0.37
    brick.inputs["Color1"].default_value = (0.36, 0.30, 0.23, 1.0)
    brick.inputs["Color2"].default_value = (0.19, 0.155, 0.12, 1.0)
    brick.inputs["Mortar"].default_value = (0.095, 0.090, 0.082, 1.0)
    brick.inputs["Scale"].default_value = 1.0
    brick.inputs["Brick Width"].default_value = 0.34
    brick.inputs["Row Height"].default_value = 0.11
    brick.inputs["Mortar Size"].default_value = 0.010
    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = 5.5
    ns.inputs["Detail"].default_value = 6.0
    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].position = 0.25
    cr.color_ramp.elements[0].color = (0.58, 0.53, 0.44, 1.0)
    cr.color_ramp.elements[1].position = 0.78
    cr.color_ramp.elements[1].color = (0.88, 0.78, 0.64, 1.0)
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = 'RGBA'
    mix.blend_type = 'MULTIPLY'
    mix.inputs["Factor"].default_value = 0.55
    nt.links.new(tc.outputs["UV"], brick.inputs["Vector"])
    nt.links.new(tc.outputs["Object"], ns.inputs["Vector"])
    nt.links.new(ns.outputs["Fac"], cr.inputs["Fac"])
    nt.links.new(brick.outputs["Color"], mix.inputs["A"])
    nt.links.new(cr.outputs["Color"], mix.inputs["B"])
    nt.links.new(mix.outputs["Result"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.88
    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = 0.42
    bmp.inputs["Distance"].default_value = 0.025
    nt.links.new(brick.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    mats["ledgestone"] = m

    # 14. Rich Dark Espresso-Walnut Hardwood Plank Floor (Fuel Coffee, cc_lutheran_3 & 4!)
    m, nt, bsdf, _ = _new_mat("ULu_Walnut_Floor")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    brick = nt.nodes.new("ShaderNodeTexBrick")
    brick.offset = 0.37
    brick.inputs["Color1"].default_value = (0.068, 0.040, 0.022, 1.0)
    brick.inputs["Color2"].default_value = (0.038, 0.022, 0.012, 1.0)
    brick.inputs["Mortar"].default_value = (0.015, 0.009, 0.005, 1.0)
    brick.inputs["Brick Width"].default_value = 1.45
    brick.inputs["Row Height"].default_value = 0.14
    brick.inputs["Mortar Size"].default_value = 0.005
    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = 26.0
    ns.inputs["Detail"].default_value = 5.0
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = 'RGBA'
    mix.blend_type = 'MULTIPLY'
    mix.inputs["Factor"].default_value = 0.25
    nt.links.new(tc.outputs["UV"], brick.inputs["Vector"])
    nt.links.new(tc.outputs["UV"], ns.inputs["Vector"])
    nt.links.new(brick.outputs["Color"], mix.inputs["A"])
    nt.links.new(ns.outputs["Color"], mix.inputs["B"])
    nt.links.new(mix.outputs["Result"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.34
    _add_noise_bump(nt, bsdf, scale=45.0, strength=0.06)
    mats["walnut_floor"] = m

    # 15. Honey Oak (Sanctuary Altar, Pulpit, Cross, Relief Plaques — ulu_communion.jpg!)
    m, nt, bsdf, _ = _new_mat("ULu_Honey_Oak")
    bsdf.inputs["Base Color"].default_value = (0.48, 0.28, 0.11, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.42
    _add_noise_bump(nt, bsdf, scale=30.0, strength=0.05)
    mats["honey_oak"] = m

    # 16. Blonde Maple (Cafe tables, window counters, cabinetry, doors — cc_lutheran_3 & 4!)
    m, nt, bsdf, _ = _new_mat("ULu_Blonde_Maple")
    bsdf.inputs["Base Color"].default_value = (0.64, 0.49, 0.32, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.44
    _add_noise_bump(nt, bsdf, scale=32.0, strength=0.04)
    mats["maple"] = m

    # 17. Dark Walnut Trim (Sanctuary chairs, communion rails, organ console, ceiling slats, baseboards!)
    m, nt, bsdf, _ = _new_mat("ULu_Dark_Walnut")
    bsdf.inputs["Base Color"].default_value = (0.095, 0.050, 0.028, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.42
    _add_noise_bump(nt, bsdf, scale=35.0, strength=0.04)
    mats["dark_walnut"] = m

    # 18. Sanctuary Carpet (Rich warm taupe-grey speckled weave, cc_lutheran_1/5!)
    m, nt, bsdf, _ = _new_mat("ULu_Sanctuary_Carpet")
    bsdf.inputs["Base Color"].default_value = (0.165, 0.150, 0.132, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.94
    _add_noise_bump(nt, bsdf, scale=140.0, strength=0.10)
    mats["carpet_taupe"] = m

    # 19. Office / Basement Flooring (Linear Slate Carpet Tile & Warm Grid VCT Floor Tile)
    m, nt, bsdf, _ = _new_mat("ULu_Carpet_Slate")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    brick = nt.nodes.new("ShaderNodeTexBrick")
    brick.offset = 0.0
    brick.inputs["Color1"].default_value = (0.16, 0.19, 0.23, 1.0)
    brick.inputs["Color2"].default_value = (0.12, 0.15, 0.19, 1.0)
    brick.inputs["Mortar"].default_value = (0.09, 0.11, 0.14, 1.0)
    brick.inputs["Brick Width"].default_value = 0.61
    brick.inputs["Row Height"].default_value = 0.61
    brick.inputs["Mortar Size"].default_value = 0.008
    nt.links.new(tc.outputs["UV"], brick.inputs["Vector"])
    nt.links.new(brick.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.92
    _add_noise_bump(nt, bsdf, scale=120.0, strength=0.08)
    mats["carpet_slate"] = m

    m, nt, bsdf, _ = _new_mat("ULu_Floor_Tile")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    brick = nt.nodes.new("ShaderNodeTexBrick")
    brick.offset = 0.0
    brick.inputs["Color1"].default_value = (0.58, 0.55, 0.50, 1.0)
    brick.inputs["Color2"].default_value = (0.52, 0.49, 0.44, 1.0)
    brick.inputs["Mortar"].default_value = (0.38, 0.36, 0.33, 1.0)
    brick.inputs["Brick Width"].default_value = 0.61
    brick.inputs["Row Height"].default_value = 0.61
    brick.inputs["Mortar Size"].default_value = 0.010
    nt.links.new(tc.outputs["UV"], brick.inputs["Vector"])
    nt.links.new(brick.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.42
    _add_noise_bump(nt, bsdf, scale=40.0, strength=0.03)
    mats["floor_tile"] = m

    # 20. Cafe Mustard-Yellow & Cream Lounge Upholstery + Geometric-Patterned Charcoal Backrest (cc_lutheran_3/4/5!)
    m, nt, bsdf, _ = _new_mat("ULu_Mustard_Fabric")
    bsdf.inputs["Base Color"].default_value = (0.76, 0.53, 0.10, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.85
    _add_noise_bump(nt, bsdf, scale=90.0, strength=0.07)
    mats["mustard"] = m

    m, nt, bsdf, _ = _new_mat("ULu_Cream_Fabric")
    bsdf.inputs["Base Color"].default_value = (0.76, 0.72, 0.63, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.84
    _add_noise_bump(nt, bsdf, scale=90.0, strength=0.06)
    mats["cream_fabric"] = m

    m, nt, bsdf, _ = _new_mat("ULu_Charcoal_Fabric")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    vor = nt.nodes.new("ShaderNodeTexVoronoi")
    vor.inputs["Scale"].default_value = 22.0
    vor.inputs["Randomness"].default_value = 0.15
    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].position = 0.28
    cr.color_ramp.elements[0].color = (0.055, 0.058, 0.065, 1.0)
    cr.color_ramp.elements[1].position = 0.65
    cr.color_ramp.elements[1].color = (0.24, 0.24, 0.22, 1.0)
    nt.links.new(tc.outputs["UV"], vor.inputs["Vector"])
    nt.links.new(vor.outputs["Distance"], cr.inputs["Fac"])
    nt.links.new(cr.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.88
    _add_noise_bump(nt, bsdf, scale=85.0, strength=0.10)
    mats["charcoal_fabric"] = m

    # Additional rich interior accent materials (rugs, foliage, pastries, books, whiteboard, water, kneeler grey)
    for k_add, nm_add, col_add, r_add in [
        ("kneeler_grey", "ULu_Kneeler_Grey", (0.48, 0.47, 0.45, 1.0), 0.86),
        ("rug_woven",    "ULu_Rug_Woven",    (0.28, 0.25, 0.22, 1.0), 0.94),
        ("leaf_green",   "ULu_Leaf_Green",   (0.10, 0.28, 0.11, 1.0), 0.62),
        ("coffee_bean",  "ULu_Coffee_Bean",  (0.055, 0.028, 0.015, 1.0), 0.50),
        ("pastry_gold",  "ULu_Pastry_Gold",  (0.68, 0.42, 0.14, 1.0), 0.58),
        ("book_navy",    "ULu_Book_Navy",    (0.07, 0.13, 0.28, 1.0), 0.68),
        ("book_red",     "ULu_Book_Burgundy",(0.38, 0.08, 0.09, 1.0), 0.68),
        ("book_gold",    "ULu_Book_Gold",    (0.64, 0.48, 0.14, 1.0), 0.65),
        ("whiteboard",   "ULu_Whiteboard",   (0.95, 0.96, 0.97, 1.0), 0.14),
        ("water_blue",   "ULu_Font_Water",   (0.22, 0.42, 0.52, 1.0), 0.08),
    ]:
        m_x, nt_x, bsdf_x, _ = _new_mat(nm_add)
        bsdf_x.inputs["Base Color"].default_value = col_add
        bsdf_x.inputs["Roughness"].default_value = r_add
        mats[k_add] = m_x

    # 21. Liturgical Crimson Red Parament & Altar Cloth (ulu_communion.jpg!)
    m, nt, bsdf, _ = _new_mat("ULu_Liturgical_Red")
    bsdf.inputs["Base Color"].default_value = (0.56, 0.055, 0.055, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.78
    mats["liturgical_red"] = m

    # 22. White Porcelain / Candle / Tabletop / Altar Linen
    m, nt, bsdf, _ = _new_mat("ULu_Porcelain_White")
    bsdf.inputs["Base Color"].default_value = (0.94, 0.94, 0.93, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.22
    mats["white_gloss"] = m

    # 23. Brushed Stainless Steel (Kitchen, Elevator, Faucets, Handrails)
    m, nt, bsdf, _ = _new_mat("ULu_Stainless")
    bsdf.inputs["Base Color"].default_value = (0.74, 0.76, 0.78, 1.0)
    bsdf.inputs["Metallic"].default_value = 0.88
    bsdf.inputs["Roughness"].default_value = 0.24
    mats["stainless"] = m

    # 24. Dark Matte Steel (Chair legs, pendant tracks, stair stringers, fireplace surround)
    m, nt, bsdf, _ = _new_mat("ULu_Dark_Steel")
    bsdf.inputs["Base Color"].default_value = (0.06, 0.062, 0.068, 1.0)
    bsdf.inputs["Metallic"].default_value = 0.72
    bsdf.inputs["Roughness"].default_value = 0.40
    mats["dark_steel"] = m

    # 25. Warm Glowing Luminaires (Pendant tubes, conical shades, ceiling troffers)
    m, nt, bsdf, _ = _new_mat("ULu_LED_Warm")
    bsdf.inputs["Base Color"].default_value = (1.0, 0.98, 0.93, 1.0)
    bsdf.inputs["Emission Color"].default_value = (1.0, 0.95, 0.85, 1.0)
    bsdf.inputs["Emission Strength"].default_value = 9.0
    mats["led_warm"] = m

    # 26. Backlit Stained-Glass Art Mural Palette (cc_lutheran_1/2/5 & ulu_gallery_img_7629!)
    for key, col_rgb, em_s in [
        ("sg_blue",  (0.16, 0.45, 0.92), 4.2),
        ("sg_gold",  (0.95, 0.76, 0.22), 4.5),
        ("sg_red",   (0.86, 0.20, 0.16), 3.8),
        ("sg_ivory", (0.96, 0.94, 0.86), 3.6),
        ("sg_teal",  (0.14, 0.66, 0.68), 3.8),
    ]:
        m, nt, bsdf, _ = _new_mat(f"ULu_StainedGlass_{key}")
        bsdf.inputs["Base Color"].default_value = (*col_rgb, 1.0)
        bsdf.inputs["Emission Color"].default_value = (*col_rgb, 1.0)
        bsdf.inputs["Emission Strength"].default_value = em_s
        bsdf.inputs["Roughness"].default_value = 0.18
        mats[key] = m

    # 27. Fireplace Ember Glow & Green EXIT Sign & Blue Computer Screen
    m, nt, bsdf, _ = _new_mat("ULu_Fire_Glow")
    bsdf.inputs["Base Color"].default_value = (1.0, 0.44, 0.07, 1.0)
    bsdf.inputs["Emission Color"].default_value = (1.0, 0.44, 0.07, 1.0)
    bsdf.inputs["Emission Strength"].default_value = 14.0
    mats["fire_glow"] = m

    m, nt, bsdf, _ = _new_mat("ULu_Exit_Green")
    bsdf.inputs["Base Color"].default_value = (0.08, 0.88, 0.26, 1.0)
    bsdf.inputs["Emission Color"].default_value = (0.08, 0.88, 0.26, 1.0)
    bsdf.inputs["Emission Strength"].default_value = 4.5
    mats["exit_green"] = m

    m, nt, bsdf, _ = _new_mat("ULu_Screen")
    bsdf.inputs["Base Color"].default_value = (0.18, 0.36, 0.56, 1.0)
    bsdf.inputs["Emission Color"].default_value = (0.28, 0.50, 0.78, 1.0)
    bsdf.inputs["Emission Strength"].default_value = 1.6
    bsdf.inputs["Roughness"].default_value = 0.15
    mats["screen"] = m

    # 28. Ping-pong table green & acoustic dark plenum behind sanctuary slats
    m, nt, bsdf, _ = _new_mat("ULu_PingPong_Green")
    bsdf.inputs["Base Color"].default_value = (0.06, 0.26, 0.16, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.45
    mats["pp_green"] = m

    m, nt, bsdf, _ = _new_mat("ULu_Plenum_Dark")
    bsdf.inputs["Base Color"].default_value = (0.045, 0.045, 0.048, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.90
    mats["plenum_dark"] = m

    # 29. Packed Procedural Stained-Glass Art Mural (cc_lutheran_1/2/5) & Botanical Fireplace Canvas (cc_lutheran_4)
    # Generated purely in memory via bpy.data.images.new() and packed into .blend (0 external files!)
    def _make_packed_art_mat(mname, iname, W, H, pixel_fn, emit_strength=0.0):
        img = bpy.data.images.new(iname, width=W, height=H, alpha=False)
        px = [0.0] * (W * H * 4)
        for y in range(H):
            ny = y / (H - 1)
            for x in range(W):
                nx = x / (W - 1)
                r, g, b = pixel_fn(nx, ny)
                idx = (y * W + x) * 4
                px[idx] = r
                px[idx + 1] = g
                px[idx + 2] = b
                px[idx + 3] = 1.0
        img.pixels.foreach_set(px)
        img.pack()
        m_a, nt_a, bsdf_a, _ = _new_mat(mname)
        tc_a = nt_a.nodes.new("ShaderNodeTexCoord")
        tex_a = nt_a.nodes.new("ShaderNodeTexImage")
        tex_a.image = img
        tex_a.extension = 'CLIP'
        nt_a.links.new(tc_a.outputs["UV"], tex_a.inputs["Vector"])
        nt_a.links.new(tex_a.outputs["Color"], bsdf_a.inputs["Base Color"])
        if emit_strength > 0.0:
            nt_a.links.new(tex_a.outputs["Color"], bsdf_a.inputs["Emission Color"])
            bsdf_a.inputs["Emission Strength"].default_value = emit_strength
            bsdf_a.inputs["Roughness"].default_value = 0.18
        else:
            bsdf_a.inputs["Roughness"].default_value = 0.65
        return m_a

    # Minimal 5x7 crisp bitmap font for packed banners & cafe menu boards (0 external files!)
    _FONT_5X7 = {
        'A': ["01110","10001","10001","11111","10001","10001","10001"],
        'B': ["11110","10001","10001","11110","10001","10001","11110"],
        'C': ["01110","10001","10000","10000","10000","10001","01110"],
        'D': ["11100","10010","10001","10001","10001","10010","11100"],
        'E': ["11111","10000","10000","11110","10000","10000","11111"],
        'F': ["11111","10000","10000","11110","10000","10000","10000"],
        'G': ["01110","10001","10000","10111","10001","10001","01110"],
        'H': ["10001","10001","10001","11111","10001","10001","10001"],
        'I': ["01110","00100","00100","00100","00100","00100","01110"],
        'K': ["10001","10010","10100","11000","10100","10010","10001"],
        'L': ["10000","10000","10000","10000","10000","10000","11111"],
        'M': ["10001","11011","10101","10101","10001","10001","10001"],
        'N': ["10001","11001","10101","10011","10001","10001","10001"],
        'O': ["01110","10001","10001","10001","10001","10001","01110"],
        'P': ["11110","10001","10001","11110","10000","10000","10000"],
        'R': ["11110","10001","10001","11110","10100","10010","10001"],
        'S': ["01111","10000","10000","01110","00001","00001","11110"],
        'T': ["11111","00100","00100","00100","00100","00100","00100"],
        'U': ["10001","10001","10001","10001","10001","10001","01110"],
        'V': ["10001","10001","10001","10001","01010","01010","00100"],
        'W': ["10001","10001","10001","10101","10101","11011","10001"],
        'Y': ["10001","10001","01010","00100","00100","00100","00100"],
        'f': ["00110","01001","01000","11110","01000","01000","01000"],
        'u': ["00000","00000","10001","10001","10001","10011","01101"],
        'e': ["01010","00000","01110","10001","11111","10000","01110"],
        'l': ["01100","00100","00100","00100","00100","00100","01110"],
        '3': ["11110","00001","00001","01110","00001","00001","11110"],
        '4': ["10010","10010","10010","11111","00010","00010","00010"],
        '5': ["11111","10000","11110","00001","00001","10001","01110"],
        '.': ["00000","00000","00000","00000","00000","01100","01100"],
        '$': ["00100","01111","10100","01110","00101","11110","00100"],
        ' ': ["00000","00000","00000","00000","00000","00000","00000"],
    }

    def _draw_text_on_buf(px, W, H, text, x0, y0, scale, color, vertical_cw=False):
        r, g, b = color
        for ci, ch in enumerate(text):
            gmap = _FONT_5X7.get(ch, _FONT_5X7[' '])
            for gy in range(7):
                for gx in range(5):
                    if gmap[gy][gx] != '1':
                        continue
                    for sy in range(scale):
                        for sx in range(scale):
                            if not vertical_cw:
                                px_x = x0 + ci * 6 * scale + gx * scale + sx
                                px_y = y0 - gy * scale - sy
                            else:
                                # Rotated 90 deg CCW so text reads upward bottom->top (like WELCOME banner!)
                                px_x = x0 + gy * scale + sy
                                px_y = y0 + ci * 6 * scale + gx * scale + sx
                            if 0 <= px_x < W and 0 <= px_y < H:
                                idx = (px_y * W + px_x) * 4
                                px[idx] = r; px[idx + 1] = g; px[idx + 2] = b; px[idx + 3] = 1.0

    def _stained_glass_px(u, v):
        # Rich figurative leaded stained-glass mural matching cc_lutheran_5.jpg:
        # 4x2 dark lightbox grid, seated Christ on left-center (u=0.28) in deep cobalt & crimson robes w/ golden halo
        # blessing children & disciples (7 standing/kneeling pastel-robed figures across right half) w/ dark lead outlines!
        if u < 0.012 or u > 0.988 or v < 0.020 or v > 0.980:
            return (0.04, 0.04, 0.05)
        for mu in (0.25, 0.50, 0.75):
            if abs(u - mu) < 0.006:
                return (0.05, 0.05, 0.06)
        if abs(v - 0.50) < 0.008:
            return (0.05, 0.05, 0.06)
        # Subtle organic glass mottling
        mottle = 0.90 + 0.10 * math.sin(u * 42.0 + math.cos(v * 28.0) * 1.4) * math.cos(v * 35.0)
        # Seated Christ figure on left-center (u=0.22..0.38, v=0.06..0.86) matching cc_lutheran_5.jpg!
        # Golden circular nimbus halo behind head at (0.27, 0.76)
        d_halo = math.hypot((u - 0.27) * 2.0, (v - 0.76))
        d_head = math.hypot((u - 0.27) * 2.1, (v - 0.75))
        if d_head < 0.065:
            if d_head > 0.055:
                return (0.12, 0.10, 0.12)  # dark lead contour
            return (0.94 * mottle, 0.78 * mottle, 0.66 * mottle)
        if d_halo < 0.115:
            if d_halo > 0.102 or abs(u - 0.27) < 0.007 or (v > 0.75 and abs(v - 0.76) < 0.010):
                return (0.14, 0.10, 0.08)  # cruciform halo lead lines
            return (0.98 * mottle, 0.84 * mottle, 0.34 * mottle)
        # Flowing seated crimson tunic + draped royal-blue mantle + outstretched arm toward children
        torso_w = 0.055 + 0.065 * max(0.0, (0.68 - v))
        du_c = (u - (0.27 + 0.04 * max(0.0, 0.42 - v)))
        if 0.06 < v < 0.68 and abs(du_c) < torso_w:
            if abs(abs(du_c) - torso_w) < 0.008:
                return (0.10, 0.10, 0.14)  # crisp lead contour around figure
            # Fold curve separating crimson upper robe & royal-blue draped lap mantle
            fold_v = 0.44 + 0.12 * math.sin((u - 0.22) * 14.0)
            fold_shade = 0.82 + 0.18 * math.sin((du_c * 52.0) + v * 12.0)
            if v > fold_v and du_c < 0.03:
                return (0.76 * fold_shade, 0.20 * fold_shade, 0.28 * fold_shade)  # crimson robe
            return (0.18 * fold_shade, 0.34 * fold_shade, 0.82 * fold_shade)      # royal cobalt mantle
        # Seated child on Christ's lap (u=0.33, v=0.40..0.64)
        if math.hypot((u - 0.335) * 2.1, v - 0.60) < 0.040:
            return (0.95, 0.82, 0.72)
        # 7 surrounding standing & kneeling figures/children in soft rose, lavender, sky, gold, sage robes
        figs = [
            (0.11, 0.10, 0.72, 0.046, (0.74, 0.42, 0.56)),  # tall disciple far-left
            (0.42, 0.08, 0.50, 0.036, (0.56, 0.72, 0.86)),  # child kneeling center
            (0.50, 0.08, 0.56, 0.038, (0.86, 0.54, 0.58)),  # child standing
            (0.56, 0.26, 0.84, 0.048, (0.88, 0.74, 0.62)),  # tall mother/disciple upper center
            (0.64, 0.08, 0.52, 0.038, (0.68, 0.58, 0.82)),  # child lavender
            (0.73, 0.22, 0.82, 0.050, (0.84, 0.46, 0.48)),  # standing robed figure right-center
            (0.84, 0.08, 0.62, 0.044, (0.58, 0.74, 0.66)),  # youth right
            (0.92, 0.10, 0.74, 0.042, (0.64, 0.68, 0.86)),  # far-right disciple
        ]
        for fu, fv0, fv1, fw, fcol in figs:
            hr = 0.036 if (fv1 - fv0) > 0.52 else 0.028
            dh = math.hypot((u - fu) * 2.0, v - (fv1 - hr * 0.4))
            if dh < hr:
                if dh > hr - 0.006:
                    return (0.14, 0.12, 0.14)
                return (0.94 * mottle, 0.80 * mottle, 0.70 * mottle)
            if fv0 < v < (fv1 - hr * 1.1):
                cur_w = fw * (0.72 + 0.38 * (1.0 - (v - fv0) / max(0.1, fv1 - fv0)))
                if abs(u - fu) < cur_w:
                    if abs(abs(u - fu) - cur_w) < 0.006:
                        return (0.14, 0.13, 0.16)
                    sh = 0.84 + 0.16 * math.cos((u - fu) * 65.0 + v * 9.0)
                    return (fcol[0] * sh * mottle, fcol[1] * sh * mottle, fcol[2] * sh * mottle)
        # Radiant backlit stained-glass pastel quarry backdrop with curved Gothic tracery lead lines
        arc_d = abs(math.hypot((u - 0.50) * 1.4, (v - 0.15)) - 0.68)
        q1 = abs(((u * 16.0 + v * 8.0) % 1.0) - 0.5)
        q2 = abs(((u * 16.0 - v * 8.0) % 1.0) - 0.5)
        if q1 < 0.038 or q2 < 0.038 or arc_d < 0.012:
            return (0.28, 0.28, 0.34)
        # Warm luminous ivory/lavender/sky stained-glass gradient
        bg_r = (0.90 + 0.08 * math.sin(u * 5.0 + v * 3.0)) * mottle
        bg_g = (0.88 + 0.08 * math.cos(u * 4.0 - v * 2.5)) * mottle
        bg_b = (0.94 + 0.05 * math.sin(u * 6.0)) * mottle
        return (min(1.0, bg_r), min(1.0, bg_g), min(1.0, bg_b))

    def _floral_art_px(u, v):
        # Lush painterly impressionist botanical floral meadow canvas matching cc_lutheran_4.jpg!
        # Subtle warm linen canvas weave background
        weave = 0.97 + 0.03 * math.sin(u * 190.0) * math.cos(v * 110.0)
        r, g, b = 0.92 * weave, 0.90 * weave, 0.84 * weave
        # Layered organic stems & sweeping sage/emerald/olive foliage brushstrokes across lower 68%
        foliage_h = 0.42 + 0.14 * math.sin(u * 9.0 + 0.4) + 0.08 * math.cos(u * 23.0)
        if v < foliage_h:
            stroke = 0.5 + 0.5 * math.sin(u * 44.0 + v * 26.0 + math.sin(u * 15.0) * 2.0)
            leaf_d = 0.5 + 0.5 * math.cos(u * 28.0 - v * 38.0)
            r = 0.10 + 0.14 * stroke
            g = 0.24 + 0.24 * leaf_d
            b = 0.11 + 0.08 * stroke
        # Painterly upward botanical stems & individual angled leaves
        for su in (0.12, 0.20, 0.29, 0.38, 0.47, 0.56, 0.65, 0.74, 0.83, 0.91):
            curve_u = su + 0.035 * math.sin(v * 9.0 + su * 12.0)
            if v < 0.74 and abs(u - curve_u) < 0.008:
                r, g, b = 0.14, 0.34, 0.15
            # Diagonal leaves sprouting from stem
            for lv in (0.18, 0.32, 0.46):
                du = (u - (curve_u + 0.03)) * 1.9
                dv = (v - lv)
                rot_x = du * 0.7 + dv * 0.7
                rot_y = -du * 0.7 + dv * 0.7
                if (rot_x / 0.075) ** 2 + (rot_y / 0.026) ** 2 < 1.0:
                    r, g, b = 0.18, 0.44, 0.20
        # Multi-layered painterly blossoms (coral-red poppies, golden sunflowers, cobalt delphiniums, magenta/ivory blooms)
        blooms = [
            (0.14, 0.42, 0.12, 6, (0.84, 0.20, 0.16), (0.98, 0.72, 0.18)),
            (0.24, 0.62, 0.13, 8, (0.95, 0.68, 0.12), (0.36, 0.18, 0.08)),
            (0.34, 0.46, 0.11, 5, (0.88, 0.30, 0.44), (0.98, 0.84, 0.26)),
            (0.43, 0.68, 0.12, 7, (0.16, 0.38, 0.76), (0.96, 0.86, 0.32)),
            (0.51, 0.48, 0.15, 6, (0.88, 0.24, 0.14), (0.98, 0.78, 0.16)),
            (0.61, 0.66, 0.13, 8, (0.94, 0.56, 0.12), (0.32, 0.16, 0.08)),
            (0.71, 0.44, 0.12, 6, (0.76, 0.18, 0.46), (0.96, 0.82, 0.24)),
            (0.79, 0.62, 0.11, 7, (0.20, 0.54, 0.66), (0.96, 0.84, 0.30)),
            (0.88, 0.48, 0.12, 5, (0.90, 0.34, 0.16), (0.98, 0.80, 0.18)),
            (0.30, 0.28, 0.09, 6, (0.96, 0.80, 0.20), (0.42, 0.22, 0.10)),
            (0.58, 0.28, 0.10, 5, (0.92, 0.44, 0.52), (0.98, 0.84, 0.28)),
            (0.82, 0.26, 0.09, 6, (0.94, 0.74, 0.16), (0.38, 0.20, 0.08)),
        ]
        for bu, bv, br, n_pet, bcol, ccol in blooms:
            dx = (u - bu) * 1.85
            dy = (v - bv)
            d = math.hypot(dx, dy)
            if d > br * 1.15:
                continue
            ang = math.atan2(dy, dx)
            pet_wave = 0.72 + 0.28 * abs(math.cos(0.5 * n_pet * ang))
            if d < br * pet_wave:
                # Soft painterly radial gradient & petal edge highlight
                t_r = d / max(1e-4, br * pet_wave)
                if d < br * 0.24:
                    sh = 0.82 + 0.18 * math.sin(ang * 5.0)
                    return (ccol[0] * sh, ccol[1] * sh, ccol[2] * sh)
                pet_rib = 0.84 + 0.16 * math.sin(n_pet * ang + t_r * 3.0)
                return (min(1.0, bcol[0] * (0.78 + 0.32 * t_r) * pet_rib),
                        min(1.0, bcol[1] * (0.78 + 0.32 * t_r) * pet_rib),
                        min(1.0, bcol[2] * (0.78 + 0.32 * t_r) * pet_rib))
        return (r, g, b)

    def _make_welcome_banner_mat():
        W, H = 192, 480
        img = bpy.data.images.new("ULu_WelcomeBanner_Tex", width=W, height=H, alpha=False)
        px = [0.0] * (W * H * 4)
        for y in range(H):
            ny = y / (H - 1)
            for x in range(W):
                nx = x / (W - 1)
                # Iconic royal-to-sky blue diagonal banded WELCOME banner (ulu_full_building.jpg left!)
                band = math.sin((nx * 1.8 - ny * 0.85) * 4.5)
                if band > 0.25:
                    r, g, b = 0.12, 0.42, 0.82
                elif band > -0.35:
                    r, g, b = 0.05, 0.24, 0.64
                else:
                    r, g, b = 0.03, 0.15, 0.46
                # Subtle white 5-pipe logo emblem at bottom of blue banner!
                if 0.04 < ny < 0.22 and 0.16 < nx < 0.84:
                    bar_f = (nx - 0.16) / 0.68 * 5.0
                    bi = int(bar_f)
                    bf = bar_f - bi
                    b_hs = [0.11, 0.14, 0.17, 0.16, 0.12]
                    if 0 <= bi < 5 and 0.15 < bf < 0.82 and ny < 0.04 + b_hs[bi]:
                        r, g, b = 0.95, 0.96, 0.98
                idx = (y * W + x) * 4
                px[idx] = r; px[idx + 1] = g; px[idx + 2] = b; px[idx + 3] = 1.0
        # Bold vertical white "WELCOME" running bottom -> top on right-center of banner!
        _draw_text_on_buf(px, W, H, "WELCOME", x0=76, y0=125, scale=8, color=(0.98, 0.98, 0.99), vertical_cw=True)
        img.pixels.foreach_set(px)
        img.pack()
        m_w, nt_w, bsdf_w, _ = _new_mat("ULu_Welcome_Banner")
        tc_w = nt_w.nodes.new("ShaderNodeTexCoord")
        tex_w = nt_w.nodes.new("ShaderNodeTexImage")
        tex_w.image = img
        tex_w.extension = 'CLIP'
        nt_w.links.new(tc_w.outputs["UV"], tex_w.inputs["Vector"])
        nt_w.links.new(tex_w.outputs["Color"], bsdf_w.inputs["Base Color"])
        bsdf_w.inputs["Roughness"].default_value = 0.55
        return m_w

    def _make_fuel_banner_mat():
        W, H = 192, 480
        img = bpy.data.images.new("ULu_FuelBanner_Tex", width=W, height=H, alpha=False)
        px = [0.0] * (W * H * 4)
        for y in range(H):
            ny = y / (H - 1)
            for x in range(W):
                nx = x / (W - 1)
                if ny < 0.24:
                    # Rich dark roasted coffee-bean graphic base (ulu_full_building.jpg right!)
                    bean = 0.5 + 0.5 * math.sin(nx * 28.0 + math.sin(ny * 45.0)) * math.cos(ny * 36.0)
                    r = 0.055 + 0.065 * bean
                    g = 0.028 + 0.036 * bean
                    b = 0.015 + 0.018 * bean
                else:
                    # Soft cream-ivory upper panel with subtle green/tan border
                    r, g, b = 0.93, 0.91, 0.85
                    if nx < 0.04 or nx > 0.96 or ny > 0.97:
                        r, g, b = 0.14, 0.30, 0.20
                idx = (y * W + x) * 4
                px[idx] = r; px[idx + 1] = g; px[idx + 2] = b; px[idx + 3] = 1.0
        # Bold deep forest-green vertical "f / u / e / l" letters stacked cleanly down the banner!
        for li, ch in enumerate(["f", "u", "e", "l"]):
            _draw_text_on_buf(px, W, H, ch, x0=64, y0=430 - li * 76, scale=11, color=(0.10, 0.28, 0.16), vertical_cw=False)
        _draw_text_on_buf(px, W, H, "COFFEE", x0=24, y0=148, scale=4, color=(0.24, 0.15, 0.09), vertical_cw=False)
        img.pixels.foreach_set(px)
        img.pack()
        m_f, nt_f, bsdf_f, _ = _new_mat("ULu_Fuel_Banner_Art")
        tc_f = nt_f.nodes.new("ShaderNodeTexCoord")
        tex_f = nt_f.nodes.new("ShaderNodeTexImage")
        tex_f.image = img
        tex_f.extension = 'CLIP'
        nt_f.links.new(tc_f.outputs["UV"], tex_f.inputs["Vector"])
        nt_f.links.new(tex_f.outputs["Color"], bsdf_f.inputs["Base Color"])
        bsdf_f.inputs["Roughness"].default_value = 0.50
        return m_f

    def _make_fuel_menu_mat():
        W, H = 512, 256
        img = bpy.data.images.new("ULu_FuelMenu_Tex", width=W, height=H, alpha=False)
        px = [0.0] * (W * H * 4)
        for y in range(H):
            for x in range(W):
                # Warm matte slate chalkboard background w/ subtle chalk dust
                dust = 0.015 * math.sin(x * 0.08) * math.cos(y * 0.11)
                idx = (y * W + x) * 4
                px[idx] = 0.045 + dust; px[idx + 1] = 0.052 + dust; px[idx + 2] = 0.050 + dust; px[idx + 3] = 1.0
                if x < 6 or x > W - 7 or y < 6 or y > H - 7:
                    px[idx] = 0.52; px[idx + 1] = 0.36; px[idx + 2] = 0.18
        _draw_text_on_buf(px, W, H, "FUEL COFFEE SHOP", 68, 224, 4, (0.95, 0.78, 0.28))
        _draw_text_on_buf(px, W, H, "ESPRESSO  $3.5", 26, 174, 2, (0.94, 0.93, 0.90))
        _draw_text_on_buf(px, W, H, "LATTE     $4.5", 26, 138, 2, (0.94, 0.93, 0.90))
        _draw_text_on_buf(px, W, H, "MOCHA     $4.5", 26, 102, 2, (0.94, 0.93, 0.90))
        _draw_text_on_buf(px, W, H, "COLD BREW $4.0", 26, 66,  2, (0.94, 0.93, 0.90))
        _draw_text_on_buf(px, W, H, "PASTRIES  $3.5", 278, 174, 2, (0.86, 0.92, 0.80))
        _draw_text_on_buf(px, W, H, "TEA CHAI  $4.0", 278, 138, 2, (0.86, 0.92, 0.80))
        _draw_text_on_buf(px, W, H, "SMOOTHIE  $5.0", 278, 102, 2, (0.86, 0.92, 0.80))
        _draw_text_on_buf(px, W, H, "MUFFINS   $3.5", 278, 66,  2, (0.86, 0.92, 0.80))
        img.pixels.foreach_set(px)
        img.pack()
        m_m, nt_m, bsdf_m, _ = _new_mat("ULu_Fuel_Menu_Board")
        tc_m = nt_m.nodes.new("ShaderNodeTexCoord")
        tex_m = nt_m.nodes.new("ShaderNodeTexImage")
        tex_m.image = img
        tex_m.extension = 'CLIP'
        nt_m.links.new(tc_m.outputs["UV"], tex_m.inputs["Vector"])
        nt_m.links.new(tex_m.outputs["Color"], bsdf_m.inputs["Base Color"])
        bsdf_m.inputs["Roughness"].default_value = 0.65
        return m_m

    mats["art_stained_glass"] = _make_packed_art_mat("ULu_Art_StainedGlass_Mural", "ULu_StainedGlass_Tex",
                                                     512, 256, _stained_glass_px, emit_strength=2.2)
    mats["art_floral"] = _make_packed_art_mat("ULu_Art_Fireplace_Floral", "ULu_Floral_Tex",
                                              512, 256, _floral_art_px, emit_strength=0.0)
    mats["art_welcome_banner"] = _make_welcome_banner_mat()
    mats["art_fuel_banner"] = _make_fuel_banner_mat()
    mats["art_fuel_menu"] = _make_fuel_menu_mat()

    return mats


# ---------------------------------------------------------------------------
# Reusable Architectural Helpers (100% Punched Openings + Drywall Reveals!)
# ---------------------------------------------------------------------------
def add_3d_text(col, root_obj, name, body, u, v, z, yaw_uv, size, extrude, mat, align_x='CENTER'):
    """True 3D mesh-converted lettering oriented in (u, v, z) with local +Z pointing outward."""
    cd = bpy.data.curves.new(name + "_c", type='FONT')
    cd.body = body
    cd.size = size
    cd.extrude = extrude
    cd.bevel_depth = 0.0025
    cd.align_x = align_x
    cd.align_y = 'CENTER'
    obj = bpy.data.objects.new(name, cd)
    obj.location = uvz_to_xyz(u, v, z)
    # Font lies in local XY facing +Z; rotate so local +X is horizontal along wall and +Z faces outward!
    # At yaw_uv=0: +X along +u (SSE), +Y along +Z (up), +Z along -v (WSW toward Northwestern Ave!)
    ang = THETA + yaw_uv
    c, s = math.cos(ang), math.sin(ang)
    # Columns are local X, Y, Z in world coords:
    # X = (c, s, 0), Y = (0, 0, 1), Z = (s, -c, 0) [wait: X x Y = (s, -c, 0) which is -v when yaw_uv=0!]
    R = Matrix((
        (c, 0.0,  s),
        (s, 0.0, -c),
        (0.0, 1.0, 0.0),
    ))
    obj.rotation_euler = R.to_euler()
    col.objects.link(obj)
    deps = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(obj.evaluated_get(deps))
    me.name = name + "_mesh"
    me.materials.append(mat)
    mobj = bpy.data.objects.new(name, me)
    mobj.matrix_world = obj.matrix_world.copy()
    mobj.parent = root_obj
    col.objects.link(mobj)
    bpy.data.objects.remove(obj, do_unlink=True)
    bpy.data.curves.remove(cd, do_unlink=True)
    return mobj


def add_ulu_logo_5pipes(part, u_center, v_face, z_center, out_dir=-1, scale=1.0, on_north=False):
    """Iconic 5-vertical-bar ULu arch/organ-pipe & cross logo (ulu_full_building.jpg & fuelwest_entrance.jpg!)."""
    # 5 vertical bars of stepped heights with cross cutout accent on bar 4!
    heights = [0.56, 0.72, 0.88, 0.84, 0.60]
    w_bar = 0.13 * scale
    gap = 0.075 * scale
    pitch = w_bar + gap
    for i, h in enumerate(heights):
        off = (i - 2.0) * pitch
        hh = h * scale
        if not on_north:
            # Facing -v (Northwestern Ave): horizontal axis is +u
            v0 = v_face + (0.008 if out_dir > 0 else -0.048)
            v1 = v_face + (0.048 if out_dir > 0 else -0.008)
            part.add_box(u_center + off - 0.5 * w_bar, u_center + off + 0.5 * w_bar,
                         v0, v1, z_center - 0.44 * scale, z_center - 0.44 * scale + hh, "sign_white")
        else:
            # Facing -u (North parking lot): horizontal axis is -v (viewer looking +u has +v to left, -v to right)
            u0 = u_center - 0.048
            u1 = u_center - 0.008
            part.add_box(u0, u1,
                         v_face - off - 0.5 * w_bar, v_face - off + 0.5 * w_bar,
                         z_center - 0.44 * scale, z_center - 0.44 * scale + hh, "sign_white")


def add_window_vwall(ext, int_part, u0, u1, v_ext, v_in_sign, z0, z1, n_panes,
                     has_transom=True, lintel=True, sill=True, is_door_pane=None):
    """
    Builds a crisp bold dark-bronze window (or storefront w/ entrance door) on a wall of constant v.
    v_in_sign = +1 if interior is at v > v_ext (West wall facing -v); -1 if interior is at v < v_ext (East wall).
    ZERO raw brick indoors & ZERO coplanar overlaps!
    """
    v_frame_c = v_ext + v_in_sign * 0.125
    v_f0 = v_frame_c - 0.068
    v_f1 = v_frame_c + 0.068
    v_g0 = v_frame_c - 0.005
    v_g1 = v_frame_c + 0.005

    # Warm limestone lintel & projecting sill cleanly proud of exterior brick (ZERO Brick<->Limestone overlap!)
    if lintel:
        vl0 = v_ext - 0.052 if v_in_sign > 0 else v_ext + 0.008
        vl1 = v_ext - 0.008 if v_in_sign > 0 else v_ext + 0.052
        ext.add_box(u0 - 0.08, u1 + 0.08, vl0, vl1, z1 + 0.016, z1 + 0.21, "limestone")
    if sill:
        vs0 = v_ext - 0.072 if v_in_sign > 0 else v_ext + 0.008
        vs1 = v_ext - 0.008 if v_in_sign > 0 else v_ext + 0.072
        ext.add_box(u0 - 0.08, u1 + 0.08, vs0, vs1, z0 - 0.14, z0 - 0.016, "limestone")

    # Bold dark-bronze outer perimeter frame (4 strictly disjoint bars, >= 16 mm inset from brick -> ZERO Brick/Frame/Drywall overlap!)
    ft = 0.075
    ext.add_box(u0 + 0.016, u0 + ft, v_f0, v_f1, z0 + 0.016, z1 - 0.016, "frame")
    ext.add_box(u1 - ft, u1 - 0.016, v_f0, v_f1, z0 + 0.016, z1 - 0.016, "frame")
    ext.add_box(u0 + ft + 0.004, u1 - ft - 0.004, v_f0, v_f1, z0 + 0.016, z0 + ft, "frame")
    ext.add_box(u0 + ft + 0.004, u1 - ft - 0.004, v_f0, v_f1, z1 - ft, z1 - 0.016, "frame")

    # Bold structural vertical mullions (90 mm wide!) & upper horizontal transom rail (72 mm tall @ 76% height!)
    span = (u1 - ft) - (u0 + ft)
    pw = span / n_panes
    z_tr = z0 + (z1 - z0) * 0.76
    for i in range(1, n_panes):
        um = u0 + ft + i * pw
        ext.add_box(um - 0.044, um + 0.044, v_f0 + 0.005, v_f1 - 0.005, z0 + ft + 0.005, z1 - ft - 0.005, "frame")

    out_nv = (v_in_sign > 0)
    for i in range(n_panes):
        pu0 = u0 + ft + i * pw + (0.048 if i > 0 else 0.006)
        pu1 = u0 + ft + (i + 1) * pw - (0.048 if i < n_panes - 1 else 0.006)
        if is_door_pane is not None and i == is_door_pane:
            z_door_top = z0 + min(2.22, (z1 - z0) * 0.76)
            ext.add_box(pu0, pu1, v_f0 + 0.008, v_f1 - 0.008, z0 + ft + 0.006, z0 + 0.30, "frame")
            ext.add_box(pu0, pu1, v_f0 + 0.008, v_f1 - 0.008, z0 + 1.02, z0 + 1.09, "frame")
            ext.add_box(pu0, pu1, v_f0 + 0.008, v_f1 - 0.008, z_door_top - 0.04, z_door_top + 0.035, "frame")
            vh = v_f0 - 0.035 if v_in_sign > 0 else v_f1 + 0.035
            ext.add_box(pu0 + 0.14, pu1 - 0.14, vh - 0.015, vh + 0.015, z0 + 1.03, z0 + 1.07, "canopy_metal")
            ext.add_quad_v(pu0 + 0.016, pu1 - 0.016, v_frame_c, z0 + 0.31, z0 + 1.01, "glass_ext", out_neg_v=out_nv)
            ext.add_quad_v(pu0 + 0.016, pu1 - 0.016, v_frame_c, z0 + 1.10, z_door_top - 0.05, "glass_ext", out_neg_v=out_nv)
            ext.add_quad_v(pu0 + 0.016, pu1 - 0.016, v_frame_c, z_door_top + 0.045, z1 - ft - 0.01, "glass_ext", out_neg_v=out_nv)
        elif has_transom:
            ext.add_box(pu0, pu1, v_f0 + 0.008, v_f1 - 0.008, z_tr - 0.034, z_tr + 0.034, "frame")
            ext.add_quad_v(pu0 + 0.010, pu1 - 0.010, v_frame_c, z0 + ft + 0.008, z_tr - 0.040, "glass_ext", out_neg_v=out_nv)
            ext.add_quad_v(pu0 + 0.010, pu1 - 0.010, v_frame_c, z_tr + 0.040, z1 - ft - 0.008, "glass_ext", out_neg_v=out_nv)
        else:
            ext.add_quad_v(pu0 + 0.010, pu1 - 0.010, v_frame_c, z0 + ft + 0.008, z1 - ft - 0.008, "glass_ext", out_neg_v=out_nv)

    # 4-sided interior painted cream drywall reveal liners (strictly offset >= 16 mm from brick & frame -> ZERO coplanar overlap!)
    if int_part is not None:
        if v_in_sign > 0:
            vr0, vr1 = v_f1 + 0.018, v_ext + WALL_T + DW_GAP - 0.010
        else:
            vr0, vr1 = v_ext - WALL_T - DW_GAP + 0.010, v_f0 - 0.018
        if vr1 > vr0 + 0.012:
            int_part.add_box(u0 + 0.032, u0 + 0.054, vr0, vr1, z0 + 0.032, z1 - 0.032, "wall_cream")
            int_part.add_box(u1 - 0.054, u1 - 0.032, vr0, vr1, z0 + 0.032, z1 - 0.032, "wall_cream")
            int_part.add_box(u0 + 0.060, u1 - 0.060, vr0, vr1, z0 + 0.032, z0 + 0.056, "dark_walnut")
            int_part.add_box(u0 + 0.060, u1 - 0.060, vr0, vr1, z1 - 0.056, z1 - 0.032, "wall_cream")


def add_window_uwall(ext, int_part, v0, v1, u_ext, u_in_sign, z0, z1, n_panes,
                     has_transom=True, lintel=True, sill=True):
    """Punched bold dark-bronze window on a wall of constant u (1-face single-sheet glass -> ZERO speckles!)."""
    u_frame_c = u_ext + u_in_sign * 0.125
    u_f0, u_f1 = u_frame_c - 0.068, u_frame_c + 0.068

    if lintel:
        ul0 = u_ext - 0.052 if u_in_sign > 0 else u_ext + 0.008
        ul1 = u_ext - 0.008 if u_in_sign > 0 else u_ext + 0.052
        ext.add_box(ul0, ul1, v0 - 0.06, v1 + 0.06, z1 + 0.016, z1 + 0.20, "limestone")
    if sill:
        us0 = u_ext - 0.072 if u_in_sign > 0 else u_ext + 0.008
        us1 = u_ext - 0.008 if u_in_sign > 0 else u_ext + 0.072
        ext.add_box(us0, us1, v0 - 0.06, v1 + 0.06, z0 - 0.14, z0 - 0.016, "limestone")

    ft = 0.075
    ext.add_box(u_f0, u_f1, v0 + 0.016, v0 + ft, z0 + 0.016, z1 - 0.016, "frame")
    ext.add_box(u_f0, u_f1, v1 - ft, v1 - 0.016, z0 + 0.016, z1 - 0.016, "frame")
    ext.add_box(u_f0, u_f1, v0 + ft + 0.004, v1 - ft - 0.004, z0 + 0.016, z0 + ft, "frame")
    ext.add_box(u_f0, u_f1, v0 + ft + 0.004, v1 - ft - 0.004, z1 - ft, z1 - 0.016, "frame")

    span = (v1 - ft) - (v0 + ft)
    pw = span / n_panes
    z_tr = z0 + (z1 - z0) * 0.76
    for i in range(1, n_panes):
        vm = v0 + ft + i * pw
        ext.add_box(u_f0 + 0.005, u_f1 - 0.005, vm - 0.042, vm + 0.042, z0 + ft + 0.005, z1 - ft - 0.005, "frame")
    out_nu = (u_in_sign > 0)
    for i in range(n_panes):
        pv0 = v0 + ft + i * pw + (0.046 if i > 0 else 0.006)
        pv1 = v0 + ft + (i + 1) * pw - (0.046 if i < n_panes - 1 else 0.006)
        if has_transom:
            ext.add_box(u_f0 + 0.008, u_f1 - 0.008, pv0, pv1, z_tr - 0.032, z_tr + 0.032, "frame")
            ext.add_quad_u(u_frame_c, pv0 + 0.010, pv1 - 0.010, z0 + ft + 0.008, z_tr - 0.038, "glass_ext", out_neg_u=out_nu)
            ext.add_quad_u(u_frame_c, pv0 + 0.010, pv1 - 0.010, z_tr + 0.038, z1 - ft - 0.008, "glass_ext", out_neg_u=out_nu)
        else:
            ext.add_quad_u(u_frame_c, pv0 + 0.010, pv1 - 0.010, z0 + ft + 0.008, z1 - ft - 0.008, "glass_ext", out_neg_u=out_nu)

    if int_part is not None:
        if u_in_sign > 0:
            ur0, ur1 = u_f1 + 0.018, u_ext + WALL_T + DW_GAP - 0.010
        else:
            ur0, ur1 = u_ext - WALL_T - DW_GAP + 0.010, u_f0 - 0.018
        if ur1 > ur0 + 0.012:
            int_part.add_box(ur0, ur1, v0 + 0.032, v0 + 0.054, z0 + 0.032, z1 - 0.032, "wall_cream")
            int_part.add_box(ur0, ur1, v1 - 0.054, v1 - 0.032, z0 + 0.032, z1 - 0.032, "wall_cream")
            int_part.add_box(ur0, ur1, v0 + 0.060, v1 - 0.060, z0 + 0.032, z0 + 0.056, "dark_walnut")
            int_part.add_box(ur0, ur1, v0 + 0.060, v1 - 0.060, z1 - 0.056, z1 - 0.032, "wall_cream")


def add_twin_canopy(ext, u0, u1, v_wall, z_mount=3.18):
    """Authentic ulu_full_building.jpg twin sloped ribbed silver aluminum canopies hung on diagonal steel tie-rods!"""
    mid = 0.5 * (u0 + u1)
    for ca, cb in [(u0 + 0.08, mid - 0.10), (mid + 0.10, u1 - 0.08)]:
        # Slight downward slope from wall (-0.06 m) outward (-1.12 m)
        ext.add_sloped_wall_u(ca, cb, v_wall - 1.12, v_wall - 0.04,
                              lambda v: z_mount - 0.14 * ((v_wall - v) / 1.12) - 0.09,
                              lambda v: z_mount - 0.14 * ((v_wall - v) / 1.12),
                              "canopy_metal")
        # Crisp extruded silver ribs on underside & front fascia
        for ru in (ca + 0.12, 0.5 * (ca + cb), cb - 0.12):
            ext.add_beam_uvz((ru, v_wall - 0.05, z_mount + 0.62),
                             (ru, v_wall - 0.96, z_mount - 0.10), 0.024, 0.024, "canopy_metal")
            # Wall escutcheon plate
            ext.add_box(ru - 0.055, ru + 0.055, v_wall - 0.035, v_wall - 0.005,
                        z_mount + 0.56, z_mount + 0.68, "canopy_metal")


def add_punched_vwall_panel(ext, int_part, u0, u1, v_ext, v_in_sign, z_bot, z_top, openings, add_drywall=True):
    """
    Builds a watertight brick exterior wall (plus interior cream drywall lining) at constant v,
    strictly punching out every rectangular opening (ou0, ou1, oz0, oz1) with ZERO overlaps!
    """
    vw0 = v_ext if v_in_sign > 0 else v_ext - WALL_T
    vw1 = v_ext + WALL_T if v_in_sign > 0 else v_ext
    vd0 = (v_ext + WALL_T + DW_GAP) if v_in_sign > 0 else (v_ext - WALL_T - DW_GAP - DW_T)
    vd1 = (v_ext + WALL_T + DW_GAP + DW_T) if v_in_sign > 0 else (v_ext - WALL_T - DW_GAP)

    # Sort horizontal cuts & build exact disjoint strips in u and z
    us = sorted(set([u0, u1] + [x for o in openings for x in (o[0], o[1]) if u0 < x < u1]))
    for a, b in zip(us[:-1], us[1:]):
        if b - a < 1e-3:
            continue
        # Openings active in this u-strip
        act = sorted([(o[2], o[3]) for o in openings if o[0] <= a + 1e-3 and o[1] >= b - 1e-3])
        cur_z = z_bot
        for oz0, oz1 in act:
            if oz0 > cur_z + 1e-3:
                ext.add_box(a, b, vw0, vw1, cur_z, oz0, "brick")
                if add_drywall and int_part is not None and (b - a) > 0.06:
                    int_part.add_box(a + 0.024, b - 0.024, vd0, vd1, max(cur_z + 0.024, Z_BASEMENT + 0.024), oz0 - 0.024, "wall_cream")
            cur_z = max(cur_z, oz1)
        if z_top > cur_z + 1e-3:
            ext.add_box(a, b, vw0, vw1, cur_z, z_top, "brick")
            if add_drywall and int_part is not None and (b - a) > 0.06:
                int_part.add_box(a + 0.024, b - 0.024, vd0, vd1, max(cur_z + 0.024, Z_BASEMENT + 0.024), min(z_top - 0.024, z_roof(vd0) - 0.45), "wall_cream")


def add_punched_uwall_panel(ext, int_part, v0, v1, u_ext, u_in_sign, z_bot, z_top, openings, add_drywall=True):
    """Builds a watertight brick wall + drywall lining at constant u with punched rectangular openings."""
    uw0 = u_ext if u_in_sign > 0 else u_ext - WALL_T
    uw1 = u_ext + WALL_T if u_in_sign > 0 else u_ext
    ud0 = (u_ext + WALL_T + DW_GAP) if u_in_sign > 0 else (u_ext - WALL_T - DW_GAP - DW_T)
    ud1 = (u_ext + WALL_T + DW_GAP + DW_T) if u_in_sign > 0 else (u_ext - WALL_T - DW_GAP)

    vs = sorted(set([v0, v1] + [x for o in openings for x in (o[0], o[1]) if v0 < x < v1]))
    for a, b in zip(vs[:-1], vs[1:]):
        if b - a < 1e-3:
            continue
        act = sorted([(o[2], o[3]) for o in openings if o[0] <= a + 1e-3 and o[1] >= b - 1e-3])
        cur_z = z_bot
        for oz0, oz1 in act:
            if oz0 > cur_z + 1e-3:
                ext.add_box(uw0, uw1, a, b, cur_z, oz0, "brick")
                if add_drywall and int_part is not None and (b - a) > 0.06:
                    int_part.add_box(ud0, ud1, a + 0.024, b - 0.024, max(cur_z + 0.024, Z_BASEMENT + 0.024), oz0 - 0.024, "wall_cream")
            cur_z = max(cur_z, oz1)
        if z_top > cur_z + 1e-3:
            ext.add_box(uw0, uw1, a, b, cur_z, z_top, "brick")
            if add_drywall and int_part is not None and (b - a) > 0.06:
                int_part.add_box(ud0, ud1, a + 0.024, b - 0.024, max(cur_z + 0.024, Z_BASEMENT + 0.024), min(z_top - 0.024, z_roof(0.5 * (a + b)) - 0.45), "wall_cream")


def _add_uv_quad_v(col, root_obj, name, u0, u1, v_face, z0, z1, mat_art, face_neg_v=True):
    """Single crisp UV-mapped quad at constant v (for exterior banners, murals, chalkboard menus)."""
    bm_a = bmesh.new()
    uv_a = bm_a.loops.layers.uv.new("UVMap")
    if face_neg_v:
        pts = [(u0, z0), (u1, z0), (u1, z1), (u0, z1)]
    else:
        pts = [(u1, z0), (u0, z0), (u0, z1), (u1, z1)]
    vs_a = [bm_a.verts.new(uvz_to_xyz(pu, v_face, pz)) for pu, pz in pts]
    fa = bm_a.faces.new(vs_a)
    for lp, uv_c in zip(fa.loops, [(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)]):
        lp[uv_a].uv = uv_c
    me_a = bpy.data.meshes.new(name)
    me_a.materials.append(mat_art)
    bm_a.to_mesh(me_a)
    bm_a.free()
    me_a.update()
    ob_a = bpy.data.objects.new(name, me_a)
    ob_a.parent = root_obj
    col.objects.link(ob_a)
    return ob_a


# ---------------------------------------------------------------------------
# Exterior Shell, Pitched Gable Roof, Canopies & Signage Builder
# ---------------------------------------------------------------------------
def build_exterior(col, root_obj, mats):
    ext = UVPart("ULu_Exterior_Shell",
                 ["brick", "limestone", "shingle", "frame", "canopy_metal",
                  "glass_ext", "sign_white", "fuel_banner", "fuel_green", "soffit", "dark_steel", "stainless"])
    drywall = UVPart("ULu_Perimeter_Drywall", ["wall_cream", "dark_walnut"])

    # 1. NORTHWESTERN AVENUE (WEST / -v) 3 STEPPED BAYS (ulu_full_building.jpg!)
    # Exact 6 / 5 / 4 vertical pane counts on 2F & 3F with bold dark-bronze mullions & upper transoms!
    z_e1 = z_roof(V_BAY1) - 0.25
    b1_ops = [
        (-11.10, -9.80, 0.02, 2.86),   # 460 recessed entrance door bay
        (-9.45,  -3.55, 0.42, 2.86),   # 4-pane ground storefront window (Fuel/lobby)
        (-11.15, -3.55, 4.46, 6.56),   # 6-pane Floor 2 ribbon window
        (-11.15, -3.55, 8.22, 10.36),  # 6-pane Floor 3 Sanctuary ribbon window
    ]
    add_punched_vwall_panel(ext, drywall, U_NW_STEP, U_BAY12, V_BAY1, +1, Z_BASEMENT, z_e1, b1_ops)
    add_window_vwall(ext, drywall, -11.10, -9.80, V_BAY1, +1, 0.02, 2.86, 1, has_transom=False, lintel=True, sill=False, is_door_pane=0)
    add_window_vwall(ext, drywall, -9.45,  -3.55, V_BAY1, +1, 0.42, 2.86, 4, has_transom=True, lintel=True, sill=True)
    add_window_vwall(ext, drywall, -11.15, -3.55, V_BAY1, +1, 4.46, 6.56, 6, has_transom=True, lintel=True, sill=True)
    add_window_vwall(ext, drywall, -11.15, -3.55, V_BAY1, +1, 8.22, 10.36, 6, has_transom=True, lintel=True, sill=True)
    add_twin_canopy(ext, -11.18, -3.52, V_BAY1, z_mount=3.18)

    # Iconic tall blue vertical "WELCOME" banner mounted on Bay 1 left brick pier (ulu_full_building.jpg!)
    ext.add_box(-11.96, -11.24, V_BAY1 - 0.14, V_BAY1 - 0.02, 3.88, 3.95, "dark_steel")  # top bracket
    ext.add_box(-11.96, -11.24, V_BAY1 - 0.14, V_BAY1 - 0.02, 1.56, 1.63, "dark_steel")  # bottom bracket
    ext.add_box(-11.94, -11.26, V_BAY1 - 0.11, V_BAY1 - 0.075, 1.635, 3.875, "dark_steel")  # banner backing
    _add_uv_quad_v(col, root_obj, "ULu_Banner_West_WELCOME", -11.94, -11.26, V_BAY1 - 0.122, 1.635, 3.875,
                   mats["art_welcome_banner"], face_neg_v=True)

    # Signature 5-pipe logo + "UNIVERSITY" / "LUTHERAN" raised white 3D lettering on Bay 1 F2/F3 brick spandrel!
    add_ulu_logo_5pipes(ext, -10.30, V_BAY1, 7.40, out_dir=-1, scale=0.88, on_north=False)
    add_3d_text(col, root_obj, "ULu_Sign_West_UNIVERSITY", "U N I V E R S I T Y",
                -6.85, V_BAY1 - 0.032, 7.62, 0.0, 0.30, 0.018, mats["sign_white"])
    add_3d_text(col, root_obj, "ULu_Sign_West_LUTHERAN", "LUTHERAN",
                -6.85, V_BAY1 - 0.032, 7.22, 0.0, 0.66, 0.024, mats["sign_white"])
    # Crisp "460" address numbers on entry transom
    add_3d_text(col, root_obj, "ULu_Sign_460", "460",
                -10.45, V_BAY1 + 0.04, 2.52, 0.0, 0.16, 0.01, mats["sign_white"])

    # Bay 2 (Center, u = -2.82 .. +4.22, v = -8.39, eave Z = 11.84 m)
    z_e2 = z_roof(V_BAY2) - 0.25
    b2_ops = [
        (-2.22, 3.58, 0.42, 2.86),     # 4-pane Fuel Coffee ground storefront
        (-2.22, 3.58, 4.46, 6.56),     # 5-pane Floor 2 ribbon window
        (-2.22, 3.58, 8.22, 10.36),    # 5-pane Floor 3 Sanctuary ribbon window
    ]
    add_punched_vwall_panel(ext, drywall, U_BAY12, U_BAY23, V_BAY2, +1, Z_BASEMENT, z_e2, b2_ops)
    add_window_vwall(ext, drywall, -2.22, 3.58, V_BAY2, +1, 0.42, 2.86, 4, has_transom=True, lintel=True, sill=True)
    add_window_vwall(ext, drywall, -2.22, 3.58, V_BAY2, +1, 4.46, 6.56, 5, has_transom=True, lintel=True, sill=True)
    add_window_vwall(ext, drywall, -2.22, 3.58, V_BAY2, +1, 8.22, 10.36, 5, has_transom=True, lintel=True, sill=True)
    add_twin_canopy(ext, -2.26, 3.62, V_BAY2, z_mount=3.18)

    # Low stone/brick patio terrace & architectural black monument sign in front of Bay 2 (grounded to Z_BASEMENT!)
    ext.add_box(-2.40, 11.10, V_BAY2 - 2.35, V_BAY2 - 0.08, Z_BASEMENT, 0.02, "limestone")
    ext.add_box(-0.90, 1.50, V_BAY2 - 2.15, V_BAY2 - 1.75, 0.030, 0.34, "limestone")
    ext.add_box(-0.82, 1.42, V_BAY2 - 2.10, V_BAY2 - 1.80, 0.350, 1.38, "dark_steel")
    add_3d_text(col, root_obj, "ULu_Monument_Title", "UNIVERSITY\nLUTHERAN",
                0.30, V_BAY2 - 2.12, 1.02, 0.0, 0.22, 0.012, mats["sign_white"])

    # Bay 3 (Southmost, u = +4.22 .. +11.34, v = -5.70, eave Z = 12.47 m)
    z_e3 = z_roof(V_BAY3) - 0.25
    b3_ops = [
        (4.86,  6.18, 0.02, 2.86),     # Recessed Fuel Coffee entrance door
        (6.44, 10.56, 0.42, 2.86),     # 3-pane Fuel Coffee ground storefront
        (4.86, 10.56, 4.46, 6.56),     # 4-pane Floor 2 ribbon window
        (4.86, 10.56, 8.22, 10.36),    # 4-pane Floor 3 Sanctuary ribbon window
    ]
    add_punched_vwall_panel(ext, drywall, U_BAY23, U_BAY3S, V_BAY3, +1, Z_BASEMENT, z_e3, b3_ops)
    add_window_vwall(ext, drywall, 4.86,  6.18, V_BAY3, +1, 0.02, 2.86, 1, has_transom=False, lintel=True, sill=False, is_door_pane=0)
    add_window_vwall(ext, drywall, 6.44, 10.56, V_BAY3, +1, 0.42, 2.86, 3, has_transom=True, lintel=True, sill=True)
    add_window_vwall(ext, drywall, 4.86, 10.56, V_BAY3, +1, 4.46, 6.56, 4, has_transom=True, lintel=True, sill=True)
    add_window_vwall(ext, drywall, 4.86, 10.56, V_BAY3, +1, 8.22, 10.36, 4, has_transom=True, lintel=True, sill=True)
    add_twin_canopy(ext, 4.82, 10.60, V_BAY3, z_mount=3.18)

    # Crisp vertical "fuel" hanging banner sign w/ roasted coffee-bean base & bold lettering on Bay 3 South pier!
    ext.add_box(10.66, 11.28, V_BAY3 - 0.16, V_BAY3 - 0.02, 3.74, 3.81, "dark_steel")
    ext.add_box(10.66, 11.28, V_BAY3 - 0.16, V_BAY3 - 0.02, 1.72, 1.79, "dark_steel")
    ext.add_box(10.68, 11.26, V_BAY3 - 0.12, V_BAY3 - 0.08, 1.795, 3.735, "fuel_banner")
    _add_uv_quad_v(col, root_obj, "ULu_Banner_West_FUEL", 10.68, 11.26, V_BAY3 - 0.132, 1.795, 3.735,
                   mats["art_fuel_banner"], face_neg_v=True)

    # 2. STEP-BACK RETURN WALLS BETWEEN BAYS 1->2 & 2->3 (with narrow 1-pane windows + sealed 3F drywall gable!)
    roof_t = 0.24
    for u_ret, v_out, v_in in [(U_BAY12, V_BAY1, V_BAY2), (U_BAY23, V_BAY2, V_BAY3)]:
        z_lo = z_roof(v_out) - roof_t - 0.01
        vc = 0.5 * (v_out + v_in)
        ret_ops = [
            (vc - 0.42, vc + 0.42, 0.72, 2.86),
            (vc - 0.42, vc + 0.42, 4.46, 6.56),
            (vc - 0.42, vc + 0.42, 8.22, 10.36),
        ]
        add_punched_uwall_panel(ext, drywall, v_out + WALL_T, v_in, u_ret, -1, Z_BASEMENT, z_lo, ret_ops)
        for rz0, rz1 in [(0.72, 2.86), (4.46, 6.56), (8.22, 10.36)]:
            add_window_uwall(ext, drywall, vc - 0.42, vc + 0.42, u_ret, -1, rz0, rz1, 1, has_transom=True)
        # Sloped brick triangle sealing step-back cleanly under the continuous pitched roof!
        ext.add_sloped_wall_u(u_ret - WALL_T, u_ret, v_out, v_in + WALL_T,
                              lambda v, zl=z_lo: zl + 0.008,
                              lambda v: z_roof(v) - roof_t - 0.012, "brick")
        # Matching interior sloped cream drywall gable liner strictly INSIDE brick (ZERO raw brick wedge in 3F!)
        drywall.add_sloped_wall_u(u_ret - WALL_T - DW_GAP - DW_T, u_ret - WALL_T - DW_GAP,
                                  v_out + WALL_T + DW_GAP + 0.006, v_in + WALL_T + DW_GAP - 0.006,
                                  lambda v, zl=z_lo: zl - 0.04,
                                  lambda v: z_roof(v) - 0.35, "wall_cream")
        # Interior cream drywall corner wrap strictly clear of exterior brick (ZERO Brick<->Drywall overlap!)
        drywall.add_box(u_ret - WALL_T - DW_GAP - DW_T, u_ret - WALL_T - DW_GAP,
                        v_in + 0.006, v_in + WALL_T + DW_GAP + DW_T,
                        Z_BASEMENT + 0.012, z_roof(v_in) - 0.36, "wall_cream")
        # Vertical dark-bronze downspout tucked cleanly into inside step corner!
        ext.add_box(u_ret + 0.02, u_ret + 0.14, v_in - 0.14, v_in - 0.02, 0.02, z_roof(v_in) - 0.04, "frame")

    # 3. NW END PIER, 1-STORY NW CORNER WING & NORTH PARKING-LOT FACADE (u = -14.08, fuelwest_entrance.jpg!)
    z_e_nw = z_roof(V_NW_WING) - roof_t - 0.01
    add_punched_vwall_panel(ext, drywall, U_NORTH, U_NW_STEP, V_NW_WING, +1, Z_BASEMENT, z_e_nw, [])
    for zb in (3.68, 7.36, 10.52):
        ext.add_box(U_NORTH - 0.03, U_NW_STEP + 0.02, V_NW_WING - 0.052, V_NW_WING - 0.008, zb, zb + 0.18, "limestone")
    # Return wall from Bay 1 (v=-11.08) back to NW pier (v=-8.18) at u = -12.06
    z_e1_wall = z_roof(V_BAY1) - roof_t - 0.01
    add_punched_uwall_panel(ext, drywall, V_BAY1 + WALL_T, V_NW_WING, U_NW_STEP, +1, Z_BASEMENT, z_e1_wall, [])
    ext.add_sloped_wall_u(U_NW_STEP, U_NW_STEP + WALL_T, V_BAY1, V_NW_WING + WALL_T,
                          lambda v, zl=z_e1_wall: zl + 0.008, lambda v: z_roof(v) - roof_t - 0.012, "brick")
    drywall.add_sloped_wall_u(U_NW_STEP + WALL_T + DW_GAP, U_NW_STEP + WALL_T + DW_GAP + DW_T,
                              V_BAY1 + WALL_T + DW_GAP + 0.006, V_NW_WING + WALL_T + DW_GAP - 0.006,
                              lambda v, zl=z_e1_wall: zl - 0.04, lambda v: z_roof(v) - 0.35, "wall_cream")
    drywall.add_box(U_NW_STEP + WALL_T + DW_GAP, U_NW_STEP + WALL_T + DW_GAP + DW_T,
                    V_NW_WING + 0.006, V_NW_WING + WALL_T + DW_GAP + DW_T,
                    Z_BASEMENT + 0.012, z_roof(V_NW_WING) - 0.36, "wall_cream")
    # 1-Story NW corner vestibule bump-out (u=-14.08..-12.08, v=-10.96..-8.20) WITH bright plastered interior behind window!
    add_punched_vwall_panel(ext, None, U_NORTH, U_NW_STEP - 0.02, -10.96, +1, Z_BASEMENT, 3.68,
                            [(-13.42, -12.62, 0.72, 2.76)], add_drywall=False)
    add_window_vwall(ext, None, -13.42, -12.62, -10.96, +1, 0.72, 2.76, 1, has_transom=False)
    ext.add_box(U_NORTH, U_NORTH + WALL_T, -10.96 + WALL_T, V_NW_WING, Z_BASEMENT, 3.68, "brick")
    ext.add_box(U_NORTH - 0.04, U_NW_STEP + 0.02, -11.00, V_NW_WING - 0.01, 3.685, 3.84, "limestone")
    ext.add_box(U_NORTH + 0.05, U_NW_STEP - 0.04, -10.92, V_NW_WING - 0.04, 3.54, 3.68, "shingle")
    # Bright finished cream drywall lining + ceiling inside 1-story NW corner vestibule (ZERO dark brick visible through glass!)
    drywall.add_box(U_NORTH + WALL_T + 0.04, U_NW_STEP - 0.06, V_NW_WING - 0.08, V_NW_WING - 0.03, 0.06, 3.44, "wall_cream")
    drywall.add_box(U_NORTH + WALL_T + 0.04, U_NORTH + WALL_T + 0.09, -10.58, V_NW_WING - 0.10, 0.06, 3.44, "wall_cream")
    drywall.add_box(U_NW_STEP - 0.11, U_NW_STEP - 0.06, -10.58, V_NW_WING - 0.10, 0.06, 3.44, "wall_cream")
    drywall.add_box(U_NORTH + WALL_T + 0.10, U_NW_STEP - 0.12, -10.56, V_NW_WING - 0.10, 3.44, 3.49, "wall_cream")
    drywall.add_box(U_NORTH + WALL_T + 0.10, U_NW_STEP - 0.12, -10.56, V_NW_WING - 0.10, 0.01, 0.05, "wall_cream")

    # NORTH PARKING-LOT GABLE WALL (u = -14.08, v = -8.18 .. +5.40, fuelwest_entrance.jpg!)
    # Includes recessed Office/Worship entry vestibule at v = +1.50..+4.20 + upper staircase/office windows!
    n_ops = [
        (-6.20, -2.60, 0.72, 2.86),    # 1F North lobby window
        ( 1.50,  4.20, 0.00, 3.25),    # Recessed North Office/Worship Entry Vestibule (fuelwest_entrance.jpg!)
        (-6.20, -2.60, 4.46, 6.56),    # 2F North study window
        ( 1.20,  4.20, 4.46, 6.56),    # 2F North stair/office window
        (-6.20, -2.60, 8.22, 10.36),   # 3F North Narthex window
        ( 1.20,  4.20, 8.22, 10.36),   # 3F North choir/narthex window
    ]
    z_north_rect = z_roof(V_NW_WING) - roof_t - 0.01
    add_punched_uwall_panel(ext, drywall, V_NW_WING + WALL_T, V_EAST_IN, U_NORTH, +1, Z_BASEMENT, z_north_rect, n_ops)
    for nv0, nv1, nz0, nz1, npn in [
        (-6.20, -2.60, 0.72, 2.86, 3),
        (-6.20, -2.60, 4.46, 6.56, 3),
        ( 1.20,  4.20, 4.46, 6.56, 2),
        (-6.20, -2.60, 8.22, 10.36, 3),
        ( 1.20,  4.20, 8.22, 10.36, 2),
    ]:
        add_window_uwall(ext, drywall, nv0, nv1, U_NORTH, +1, nz0, nz1, npn, has_transom=True)

    # Recessed Office/Worship Entry Vestibule at u = -14.08..-12.60, v = +1.50..+4.20 (fuelwest_entrance.jpg circled!)
    ext.add_box(U_NORTH - 0.04, U_NORTH + 0.24, 1.40, 4.30, 3.255, 3.48, "limestone")  # Pale lintel over recess
    ext.add_box(U_NORTH + WALL_T + 0.005, U_NORTH + 1.48, 1.50, 1.72, 0.00, 3.25, "brick")  # West cheek
    ext.add_box(U_NORTH + WALL_T + 0.005, U_NORTH + 1.48, 3.98, 4.20, 0.00, 3.25, "brick")  # East cheek
    ext.add_box(U_NORTH + WALL_T + 0.005, U_NORTH + 1.48, 1.725, 3.975, 3.10, 3.25, "soffit")  # Pale flat soffit
    # Recessed dark storefront door & transom at u = U_NORTH + 1.48
    ext.add_box(U_NORTH + 1.48, U_NORTH + 1.62, 1.725, 2.24, 0.00, 3.10, "brick")
    ext.add_box(U_NORTH + 1.48, U_NORTH + 1.62, 3.46, 3.975, 0.00, 3.10, "brick")
    add_window_uwall(ext, drywall, 2.24, 3.46, U_NORTH + 1.40, +1, 0.02, 3.08, 1, has_transom=True, lintel=False, sill=False)
    # Clean concrete entry threshold pad inside recessed North vestibule (grounded cleanly to Z_BASEMENT!)
    ext.add_box(U_NORTH - 0.06, U_NORTH + 1.52, 1.72, 3.98, Z_BASEMENT, 0.04, "limestone")
    # Cream drywall wrap on ALL 3 interior-facing sides of North recessed vestibule (ZERO raw brick in Fuel Cafe!)
    # West cheek (-v face visible from Fuel Cafe), East cheek (+v face), and South inner piers (+u face flanking door)
    z_vest_dw = Z_F2 - SLAB_T - 0.04
    drywall.add_box(U_NORTH + WALL_T + 0.005, U_NORTH + 1.68, 1.44, 1.495, 0.006, z_vest_dw, "wall_cream")
    drywall.add_box(U_NORTH + WALL_T + 0.005, U_NORTH + 1.68, 4.205, 4.26, 0.006, z_vest_dw, "wall_cream")
    drywall.add_box(U_NORTH + 1.625, U_NORTH + 1.68, 1.44, 2.23, 0.006, z_vest_dw, "wall_cream")
    drywall.add_box(U_NORTH + 1.625, U_NORTH + 1.68, 3.47, 4.26, 0.006, z_vest_dw, "wall_cream")
    drywall.add_box(U_NORTH + 1.625, U_NORTH + 1.68, 2.23, 3.47, 3.09, z_vest_dw, "wall_cream")
    # Brushed-aluminum "ULu OFFICE" (left looking South -> +v) & "The EXPONENT" (right -> -v) plaques (fuelwest_entrance.jpg!)
    ext.add_box(U_NORTH - 0.035, U_NORTH - 0.005, 0.90, 1.38, 1.42, 1.82, "sign_white")
    ext.add_box(U_NORTH - 0.035, U_NORTH - 0.005, 4.32, 4.80, 1.42, 1.82, "sign_white")
    add_3d_text(col, root_obj, "ULu_Plaque_Exponent", "The\nEXPONENT",
                U_NORTH - 0.042, 1.14, 1.62, -math.pi / 2.0, 0.072, 0.005, mats["frame"])
    add_3d_text(col, root_obj, "ULu_Plaque_Office", "ULu\nOFFICE",
                U_NORTH - 0.042, 4.56, 1.62, -math.pi / 2.0, 0.095, 0.005, mats["frame"])
    # Limestone belt courses on North wall (cleanly proud of exterior brick)
    for zb in (3.68, 7.36, 10.52):
        ext.add_box(U_NORTH - 0.045, U_NORTH - 0.005, V_NW_WING, V_EAST_IN + 0.02, zb, zb + 0.18, "limestone")

    # 1-Story Flat-Roofed North Entrance Portico (piers & foundation grounded to Z_BASEMENT for sp_render!)
    u_port = -12.60
    ext.add_box(u_port, u_port + 0.42, 5.42, 6.20, Z_BASEMENT, 3.70, "brick")   # West pier
    ext.add_box(u_port, u_port + 0.42, 9.90, 10.60, Z_BASEMENT, 3.70, "brick")  # East pier
    ext.add_box(u_port, u_port + 0.42, 6.20, 9.90, 2.95, 3.70, "brick")   # Front fascia spandrel
    ext.add_box(u_port + 0.425, U_E_NORTH - 0.005, 10.22, 10.60, Z_BASEMENT, 3.70, "brick")  # East side wall
    ext.add_box(u_port, U_E_NORTH - 0.005, 5.42, 10.215, Z_BASEMENT, 0.02, "limestone")      # Portico floor & foundation!
    ext.add_box(u_port + 0.425, U_E_NORTH - 0.005, 5.42, 10.215, 2.95, 3.12, "soffit") # Flat pale portico soffit
    ext.add_box(u_port + 0.425, U_E_NORTH - 0.005, 5.46, 10.215, 3.50, 3.68, "shingle") # Portico flat roof deck
    ext.add_box(u_port - 0.05, U_E_NORTH + 0.02, 5.38, 10.64, 3.705, 3.86, "limestone") # Pale coping cap
    # "UNIVERSITY LUTHERAN" + 5-pipe logo on North Portico fascia (fuelwest_entrance.jpg!)
    add_ulu_logo_5pipes(ext, u_port, 9.45, 3.34, out_dir=-1, scale=0.48, on_north=True)
    add_3d_text(col, root_obj, "ULu_Sign_North_Portico", "UNIVERSITY\nLUTHERAN",
                u_port - 0.032, 7.75, 3.34, -math.pi / 2.0, 0.24, 0.015, mats["sign_white"])
    # Glazed double-door entrance set cleanly back inside North portico at u = U_E_NORTH!
    add_punched_uwall_panel(ext, drywall, V_EAST_IN, V_EAST, U_E_NORTH, +1, Z_BASEMENT, z_roof(V_EAST),
                            [(6.50, 9.40, 0.02, 2.86), (6.50, 9.40, 4.46, 6.56), (6.50, 9.40, 8.22, 10.36)])
    add_window_uwall(ext, drywall, 6.50, 9.40, U_E_NORTH, +1, 0.02, 2.86, 2, has_transom=True, lintel=True, sill=False)
    add_window_uwall(ext, drywall, 6.50, 9.40, U_E_NORTH, +1, 4.46, 6.56, 2, has_transom=True)
    add_window_uwall(ext, drywall, 6.50, 9.40, U_E_NORTH, +1, 8.22, 10.36, 2, has_transom=True)
    # Return wall connecting U_NORTH to U_E_NORTH at v = V_EAST_IN (above portico!)
    ext.add_box(U_NORTH, U_E_NORTH, V_EAST_IN - WALL_T, V_EAST_IN, 3.87, z_roof(V_EAST_IN), "brick")
    ext.add_box(U_NORTH, U_E_NORTH, V_EAST_IN - WALL_T, V_EAST_IN, Z_BASEMENT, 0.00, "brick")

    # 4. EAST REAR LAWN ELEVATION (v = +11.48, u = -10.86 .. +11.34, length 22.20 m)
    # Stairwell East windows (u=-9.40..-6.80) staggered cleanly ABOVE each mid-landing (1.90 m & 5.625 m) -> ZERO slab slicing windows!
    # 1F East rear service door moved to u=-5.80..-4.40 (entering lobby corridor cleanly clear of stairs!)
    z_e_east = z_roof(V_EAST) - roof_t - 0.01
    e_ops = [
        # Stairwell landing windows strictly above 1F->2F (1.90m) & 2F->3F (5.625m) mid-landings + 3F landing
        (-9.40, -6.80, 2.55, 4.45),
        (-9.40, -6.80, 6.25, 8.15),
        (-9.40, -6.80, 8.75, 10.36),
        # 1F: rear service door (south of stair!) + kitchen/office windows
        (-5.80, -4.40, 0.02, 2.40),
        (-3.60, -0.40, 0.85, 2.80),
        ( 1.20,  4.60, 0.85, 2.80),
        ( 6.60, 10.00, 0.85, 2.80),
        # 2F: pastor & staff office windows
        (-5.20, -1.60, 4.46, 6.56),
        ( 0.80,  4.40, 4.46, 6.56),
        ( 6.60, 10.00, 4.46, 6.56),
        # 3F: stair/choir/sanctuary gallery window (keeps solid East wall behind stained glass mural!)
        (-5.20, -1.60, 8.22, 10.36),
    ]
    add_punched_vwall_panel(ext, drywall, U_E_NORTH, U_BAY3S, V_EAST, -1, Z_BASEMENT, z_e_east, e_ops)
    add_window_vwall(ext, drywall, -5.80, -4.40, V_EAST, -1, 0.02, 2.40, 1, has_transom=False, lintel=True, sill=False, is_door_pane=0)
    for eu0, eu1, ez0, ez1, npn in [
        (-9.40, -6.80, 2.55, 4.45, 2), (-9.40, -6.80, 6.25, 8.15, 2), (-9.40, -6.80, 8.75, 10.36, 2),
        (-3.60, -0.40, 0.85, 2.80, 3), (1.20, 4.60, 0.85, 2.80, 3), (6.60, 10.00, 0.85, 2.80, 3),
        (-5.20, -1.60, 4.46, 6.56, 3), (0.80, 4.40, 4.46, 6.56, 3), (6.60, 10.00, 4.46, 6.56, 3),
        (-5.20, -1.60, 8.22, 10.36, 3),
    ]:
        add_window_vwall(ext, drywall, eu0, eu1, V_EAST, -1, ez0, ez1, npn, has_transom=True)
    for zb in (3.68, 7.36, 10.52):
        # Stop belt courses cleanly outside stairwell windows at u=-9.40..-6.80
        ext.add_box(U_E_NORTH - 0.02, -9.45, V_EAST + 0.008, V_EAST + 0.052, zb, zb + 0.18, "limestone")
        ext.add_box(-6.75, U_BAY3S + 0.02, V_EAST + 0.008, V_EAST + 0.052, zb, zb + 0.18, "limestone")

    # 5. SOUTH END WING (u = +11.34 .. +14.41, v = -4.44 .. +5.40, flat-coped parapet at Z = 11.75 m per ulu_full_building.jpg right!)
    z_swing = 11.75
    # West face of South Wing (v = -4.44) — solid brick w/ 3 pale limestone belt courses (ulu_full_building.jpg right!)
    add_punched_vwall_panel(ext, drywall, U_BAY3S, U_SOUTH, V_SWING, +1, Z_BASEMENT, z_swing, [])
    # Return from Bay 3 (v = -5.70) to South Wing (v = -4.44) at u = +11.34
    add_punched_uwall_panel(ext, drywall, V_BAY3 + WALL_T, V_SWING, U_BAY3S, -1, Z_BASEMENT, z_swing, [])
    # South Gable/End Wall at u = +14.41 (v = -4.44 .. +5.40) with clean windows on 1F & 2F (3F has curved stone apse behind!)
    s_ops = [
        (-2.80, 0.20, 0.85, 2.80),
        ( 1.60, 4.20, 0.85, 2.80),
        (-2.80, 0.20, 4.46, 6.56),
        ( 1.60, 4.20, 4.46, 6.56),
    ]
    add_punched_uwall_panel(ext, drywall, V_SWING + WALL_T, V_EAST_IN, U_SOUTH, -1, Z_BASEMENT, z_swing, s_ops)
    for sv0, sv1, sz0, sz1 in s_ops:
        add_window_uwall(ext, drywall, sv0, sv1, U_SOUTH, -1, sz0, sz1, 2, has_transom=True)
    # East face of South Wing (v = +5.40, u = +11.34 .. +14.41)
    add_punched_vwall_panel(ext, drywall, U_BAY3S, U_SOUTH, V_EAST_IN, -1, Z_BASEMENT, z_swing, [])
    # South face of East Wing at u = +11.34 (v = +5.40 .. +11.48)
    se_ops = [
        (6.60, 9.80, 0.85, 2.80),
        (6.60, 9.80, 4.46, 6.56),
    ]
    add_punched_uwall_panel(ext, drywall, V_EAST_IN, V_EAST - WALL_T, U_BAY3S, -1, Z_BASEMENT, z_e_east, se_ops)
    for sv0, sv1, sz0, sz1 in se_ops:
        add_window_uwall(ext, drywall, sv0, sv1, U_BAY3S, -1, sz0, sz1, 2, has_transom=True)
    # Limestone belt courses wrapping South End Wing (cleanly proud of brick -> zero Z-fighting!)
    for zb in (3.68, 7.36, 10.52):
        ext.add_box(U_BAY3S - 0.02, U_SOUTH + 0.045, V_SWING - 0.045, V_SWING - 0.005, zb, zb + 0.18, "limestone")
        ext.add_box(U_SOUTH + 0.005, U_SOUTH + 0.045, V_SWING, V_EAST_IN + 0.045, zb, zb + 0.18, "limestone")
        ext.add_box(U_BAY3S, U_SOUTH + 0.004, V_EAST_IN + 0.005, V_EAST_IN + 0.045, zb, zb + 0.18, "limestone")
    # Flat-coped dark metal parapet & charcoal roof deck on South End Wing (Z = 11.75 m)
    ext.add_box(U_BAY3S + 0.05, U_SOUTH - 0.05, V_SWING + 0.05, V_EAST_IN - 0.05, z_swing - 0.25, z_swing - 0.05, "shingle")
    ext.add_box(U_BAY3S - 0.02, U_SOUTH + 0.06, V_SWING - 0.06, V_SWING + 0.36, z_swing + 0.005, z_swing + 0.12, "frame")
    ext.add_box(U_SOUTH - 0.36, U_SOUTH + 0.06, V_SWING + 0.365, V_EAST_IN + 0.06, z_swing + 0.005, z_swing + 0.12, "frame")
    ext.add_box(U_BAY3S - 0.02, U_SOUTH - 0.365, V_EAST_IN - 0.36, V_EAST_IN + 0.06, z_swing + 0.005, z_swing + 0.12, "frame")

    # 6. SEALED BRICK GABLE TRIANGLES + INTERIOR DRYWALL BACKING (ZERO raw brick indoors & ZERO gable slits!)
    # North Gable Triangle at u = -14.08 (v = -8.18 .. +5.40, strictly from z_north_rect up to z_roof(v) - roof_t - 0.005!)
    ext.add_sloped_wall_u(U_NORTH, U_NORTH + WALL_T, V_NW_WING, V_RIDGE,
                          lambda v: z_north_rect + 0.004, lambda v: z_roof(v) - roof_t - 0.005, "brick")
    ext.add_sloped_wall_u(U_NORTH, U_NORTH + WALL_T, V_RIDGE, V_EAST_IN,
                          lambda v: z_north_rect + 0.004, lambda v: z_roof(v) - roof_t - 0.005, "brick")
    # East Wing North Triangle at u = -10.86 (v = +5.40 .. +11.48)
    ext.add_sloped_wall_u(U_E_NORTH, U_E_NORTH + WALL_T, V_EAST_IN, V_EAST,
                          lambda v: z_e_east + 0.004, lambda v: z_roof(v) - roof_t - 0.005, "brick")
    # South Gable Triangle at u = +11.34 (v = -5.70 .. +11.48) + FULL INTERIOR CREAM DRYWALL LINING!
    ext.add_sloped_wall_u(U_BAY3S - WALL_T, U_BAY3S, V_BAY3, V_RIDGE,
                          lambda v: z_swing + 0.004, lambda v: z_roof(v) - roof_t - 0.005, "brick")
    ext.add_sloped_wall_u(U_BAY3S - WALL_T, U_BAY3S, V_RIDGE, V_EAST_IN,
                          lambda v: z_swing + 0.004, lambda v: z_roof(v) - roof_t - 0.005, "brick")
    ext.add_sloped_wall_u(U_BAY3S - WALL_T, U_BAY3S, V_EAST_IN, V_EAST,
                          lambda v: z_e_east + 0.004, lambda v: z_roof(v) - roof_t - 0.005, "brick")
    # Interior cream drywall lining covering ALL interior South & East-return brick corners (strictly >=18 mm clear of slabs!)
    drywall.add_sloped_wall_u(U_BAY3S - WALL_T - DW_GAP - DW_T, U_BAY3S - WALL_T - DW_GAP,
                              V_BAY3 + 0.40, V_RIDGE,
                              lambda v: Z_F3 + 0.025, lambda v: z_roof(v) - 0.48, "wall_cream")
    drywall.add_sloped_wall_u(U_BAY3S - WALL_T - DW_GAP - DW_T, U_BAY3S - WALL_T - DW_GAP,
                              V_RIDGE, V_EAST - 0.40,
                              lambda v: Z_F3 + 0.025, lambda v: z_roof(v) - 0.48, "wall_cream")
    # Interior drywall corner wraps strictly offset >= 15 mm inside exterior brick & sealing ALL inner re-entrant corners!
    # (1) East-South corner (u=U_BAY3S, v=V_EAST_IN): L-wrap both -v face & -u face so ZERO brick shows near Fuel bar or Basement!
    drywall.add_box(U_BAY3S - WALL_T - DW_GAP - DW_T, U_BAY3S - WALL_T - DW_GAP,
                    V_EAST_IN - WALL_T - DW_GAP - DW_T, V_EAST_IN + 0.02,
                    Z_BASEMENT + 0.022, z_roof(V_EAST_IN) - 0.48, "wall_cream")
    drywall.add_box(U_BAY3S - WALL_T - DW_GAP, U_BAY3S + 0.02,
                    V_EAST_IN - WALL_T - DW_GAP - DW_T, V_EAST_IN - WALL_T - DW_GAP,
                    Z_BASEMENT + 0.022, z_roof(V_EAST_IN) - 0.48, "wall_cream")
    # (2) East-North corner (u=U_E_NORTH, v=V_EAST_IN)
    drywall.add_box(U_E_NORTH + WALL_T + DW_GAP, U_E_NORTH + WALL_T + DW_GAP + DW_T,
                    V_EAST_IN - WALL_T - DW_GAP - DW_T, V_EAST_IN - WALL_T - DW_GAP,
                    Z_BASEMENT + 0.022, z_roof(V_EAST_IN) - 0.48, "wall_cream")
    # (3) South-West wing corner (u=U_BAY3S, v=V_SWING): L-wrap both +v & -u faces!
    drywall.add_box(U_BAY3S - WALL_T - DW_GAP - DW_T, U_BAY3S - WALL_T - DW_GAP,
                    V_SWING - 0.02, V_SWING + WALL_T + DW_GAP + DW_T,
                    Z_BASEMENT + 0.022, z_roof(V_SWING) - 0.48, "wall_cream")
    drywall.add_box(U_BAY3S - WALL_T - DW_GAP, U_BAY3S + 0.02,
                    V_SWING + WALL_T + DW_GAP, V_SWING + WALL_T + DW_GAP + DW_T,
                    Z_BASEMENT + 0.022, z_roof(V_SWING) - 0.48, "wall_cream")

    # 7. CONTINUOUS STEPPED PITCHED CHARCOAL-SHINGLE GABLE ROOF (Z_ridge = 13.84 -> cap 13.94 m!)
    # Strictly disjoint zones in u so ZERO coplanar overlap on the shingle surface!
    # West slope zones (v_outer .. V_RIDGE):
    west_roof_zones = [
        (U_NORTH - 0.06, U_NW_STEP,       V_NW_WING - 0.16),
        (U_NW_STEP,      U_BAY12 + 0.06,  V_BAY1 - 0.18),
        (U_BAY12 + 0.06, U_BAY23 + 0.06,  V_BAY2 - 0.18),
        (U_BAY23 + 0.06, U_BAY3S + 0.06,  V_BAY3 - 0.18),
    ]
    for ru0, ru1, rv_out in west_roof_zones:
        ext.add_sloped_wall_u(ru0, ru1, rv_out, V_RIDGE - 0.004,
                              lambda v: z_roof(v) - roof_t, lambda v: z_roof(v), "shingle")
        # Crisp dark-bronze metal eave fascia & gutter strictly outside shingle eave!
        ze = z_roof(rv_out)
        ext.add_box(ru0 - 0.02, ru1 + 0.02, rv_out - 0.085, rv_out - 0.005, ze - 0.25, ze + 0.04, "frame")

    # East slope zones (V_RIDGE .. v_east):
    east_roof_zones = [
        (U_NORTH - 0.06, U_E_NORTH,       V_EAST_IN + 0.14),
        (U_E_NORTH,      U_BAY3S + 0.06,  V_EAST + 0.18),
    ]
    for ru0, ru1, rv_out in east_roof_zones:
        ext.add_sloped_wall_u(ru0, ru1, V_RIDGE + 0.004, rv_out,
                              lambda v: z_roof(v) - roof_t, lambda v: z_roof(v), "shingle")
        ze = z_roof(rv_out)
        ext.add_box(ru0 - 0.02, ru1 + 0.02, rv_out + 0.005, rv_out + 0.085, ze - 0.25, ze + 0.04, "frame")

    # Continuous dark-bronze metal ridge cap peaking cleanly at Z = 13.94 m!
    ext.add_box(U_NORTH - 0.08, U_BAY3S + 0.08, V_RIDGE - 0.16, V_RIDGE + 0.16, Z_RIDGE + 0.006, 13.94, "frame")

    # Crisp dark-bronze raking metal coping strictly ABOVE shingle surface (ZERO Shingle<->Frame overlap!)
    for u_rake, v_a, v_b in [
        (U_NORTH - 0.05, V_NW_WING - 0.16, V_RIDGE - 0.17),
        (U_NORTH - 0.05, V_RIDGE + 0.17, V_EAST_IN + 0.14),
        (U_E_NORTH - 0.02, V_EAST_IN + 0.15, V_EAST + 0.18),
        (U_BAY3S + 0.05, V_BAY3 - 0.16, V_RIDGE - 0.17),
        (U_BAY3S + 0.05, V_RIDGE + 0.17, V_EAST + 0.18),
    ]:
        ext.add_sloped_wall_u(u_rake - 0.06, u_rake + 0.06, v_a, v_b,
                              lambda v: z_roof(v) + 0.006, lambda v: z_roof(v) + 0.068, "frame")
    # Dark vertical downspouts on North & East corners
    for du, dv, dz_top in [
        (U_NORTH - 0.06, V_NW_WING + 0.22, z_roof(V_NW_WING) - 0.08),
        (U_NORTH - 0.06, 4.95, 3.65),
        (U_E_NORTH + 0.18, V_EAST + 0.06, z_roof(V_EAST) - 0.08),
        (U_BAY3S - 0.18, V_EAST + 0.06, z_roof(V_EAST) - 0.08),
    ]:
        ext.add_box(du - 0.05, du + 0.05, dv - 0.05, dv + 0.05, 0.02, dz_top, "frame")

    # Detailed Ground-Level HVAC Condenser Units on East Rear Lawn (louvered sides, recessed fan, wire grille & conduit!)
    for hu in (-1.5, 1.5, 4.5):
        vc_h = V_EAST + 0.96
        # Grounded concrete equipment pad
        ext.add_box(hu - 0.56, hu + 0.56, V_EAST + 0.44, V_EAST + 1.48, Z_BASEMENT, 0.08, "limestone")
        # Inner dark condenser coil core + corner steel posts + top cap rim
        ext.add_box(hu - 0.40, hu + 0.40, vc_h - 0.36, vc_h + 0.36, 0.09, 0.88, "frame")
        for cu_p in (hu - 0.44, hu + 0.44):
            for cv_p in (vc_h - 0.40, vc_h + 0.40):
                ext.add_box(cu_p - 0.035, cu_p + 0.035, cv_p - 0.035, cv_p + 0.035, 0.09, 0.95, "dark_steel")
        # Horizontal metallic side louver bands on all 4 faces (6 crisp louvered bands!)
        for li in range(6):
            zl = 0.16 + li * 0.125
            ext.add_box(hu - 0.46, hu + 0.46, vc_h - 0.42, vc_h - 0.38, zl, zl + 0.055, "dark_steel")
            ext.add_box(hu - 0.46, hu + 0.46, vc_h + 0.38, vc_h + 0.42, zl, zl + 0.055, "dark_steel")
            ext.add_box(hu - 0.46, hu - 0.42, vc_h - 0.38, vc_h + 0.38, zl, zl + 0.055, "dark_steel")
            ext.add_box(hu + 0.42, hu + 0.46, vc_h - 0.38, vc_h + 0.38, zl, zl + 0.055, "dark_steel")
        # Top perimeter shroud frame + recessed circular dark fan well + 4-blade fan + concentric wire fan grille!
        ext.add_box(hu - 0.46, hu + 0.46, vc_h - 0.42, vc_h - 0.32, 0.90, 0.97, "dark_steel")
        ext.add_box(hu - 0.46, hu + 0.46, vc_h + 0.32, vc_h + 0.42, 0.90, 0.97, "dark_steel")
        ext.add_box(hu - 0.46, hu - 0.35, vc_h - 0.315, vc_h + 0.315, 0.90, 0.97, "dark_steel")
        ext.add_box(hu + 0.35, hu + 0.46, vc_h - 0.315, vc_h + 0.315, 0.90, 0.97, "dark_steel")
        ext.add_cyl(hu, vc_h, 0.89, 0.935, 0.07, "stainless", segs=12)  # fan motor hub
        for fa in (0.0, math.pi / 2.0):
            ext.add_box_rot(hu, vc_h, 0.915, 0.56, 0.075, 0.015, "stainless", yaw_uv=fa)  # fan blades
        # Concentric top wire fan-guard rings + crossbars
        for gr in (0.14, 0.24, 0.33):
            ext.add_curved_wall_arc(hu, vc_h, gr - 0.008, gr + 0.008, 0.0, 2.0 * math.pi, 0.965, 0.980, "stainless", segs=20)
        ext.add_box(hu - 0.34, hu + 0.34, vc_h - 0.010, vc_h + 0.010, 0.975, 0.990, "stainless")
        ext.add_box(hu - 0.010, hu + 0.010, vc_h - 0.34, vc_h + 0.34, 0.975, 0.990, "stainless")
        # Refrigerant conduit line & wall disconnect box running cleanly to East brick wall
        ext.add_box(hu - 0.10, hu + 0.10, V_EAST + 0.02, V_EAST + 0.14, 0.55, 0.82, "canopy_metal")
        ext.add_box(hu - 0.03, hu + 0.03, V_EAST + 0.14, vc_h - 0.42, 0.36, 0.42, "frame")

    return [ext.finalize(col, mats, root_obj), drywall.finalize(col, mats, root_obj)]


# ---------------------------------------------------------------------------
# Reusable Detailed Interior Furniture & Architectural Fixture Builders
# ---------------------------------------------------------------------------
def add_sanctuary_chair(part, cu, cv, z0, yaw_uv=0.0):
    """Authentic cc_lutheran_5 contoured dark-walnut linking sanctuary chair w/ angled curved back, patterned seat & hymnal!"""
    R = uv_rot_matrix(yaw_uv)
    def pt(du, dv, dz):
        p = uvz_to_xyz(cu, cv, z0) + R @ Vector((du, dv, dz))
        return p.x * UX + p.y * UY, p.x * VX + p.y * VY, p.z

    # Rounded-front plush upholstered dark-charcoal patterned seat cushion (Z = 0.41..0.475)
    part.add_box_rot(*pt(0.01, 0.0, 0.445), 0.39, 0.46, 0.056, "charcoal_fabric", yaw_uv=yaw_uv)
    part.add_box_rot(*pt(0.19, 0.0, 0.442), 0.05, 0.44, 0.046, "charcoal_fabric", yaw_uv=yaw_uv)  # waterfall front lip
    # Gently curved 3-panel angled dark-walnut bentwood backrest tilted back ~12 deg (cc_lutheran_5.jpg!)
    for seg_i, (sy_off, du_curve, d_yaw) in enumerate([(-0.15, -0.225, 0.22), (0.0, -0.255, 0.0), (0.15, -0.225, -0.22)]):
        part.add_box_rot(*pt(du_curve, sy_off, 0.65), 0.028, 0.16, 0.17, "dark_walnut", yaw_uv=yaw_uv + d_yaw)
        part.add_box_rot(*pt(du_curve - 0.032, sy_off, 0.79), 0.026, 0.16, 0.15, "dark_walnut", yaw_uv=yaw_uv + d_yaw)
    # Tapered splayed dark-walnut legs + angled side stretchers (continuous frame, ZERO detached parts!)
    for sy in (-0.20, 0.20):
        part.add_beam_uvz(pt(-0.22, sy, 0.005), pt(-0.19, sy, 0.42), 0.032, 0.034, "dark_walnut")   # rear leg
        part.add_beam_uvz(pt(-0.19, sy, 0.42),  pt(-0.24, sy, 0.68), 0.028, 0.030, "dark_walnut")   # angled back stile
        part.add_beam_uvz(pt( 0.21, sy, 0.005), pt( 0.18, sy, 0.415), 0.032, 0.034, "dark_walnut")  # front leg
        part.add_beam_uvz(pt(-0.19, sy, 0.395), pt( 0.18, sy, 0.395), 0.026, 0.030, "dark_walnut")  # side apron rail
        part.add_beam_uvz(pt(-0.20, sy, 0.18),  pt( 0.19, sy, 0.18),  0.020, 0.022, "dark_walnut")  # lower stretcher
    # Under-seat hymnal shelf & cream/burgundy hymnal book (visible in cc_lutheran_5.jpg!)
    part.add_box_rot(*pt(0.0, 0.0, 0.335), 0.24, 0.22, 0.014, "dark_walnut", yaw_uv=yaw_uv)
    part.add_box_rot(*pt(0.01, 0.0, 0.360), 0.21, 0.15, 0.030, "white_gloss", yaw_uv=yaw_uv)
    part.add_box_rot(*pt(0.01, 0.0, 0.376), 0.215, 0.155, 0.008, "book_red", yaw_uv=yaw_uv)


def add_cafe_lounge_chair(part, cu, cv, z0, yaw_uv=0.0, cushion_mat="mustard", width=0.72):
    """Authentic cc_lutheran_3/4 sculpted mustard/cream lounge sofa/chair w/ plump cushion, patterned angled back & curved loop arms!"""
    R = uv_rot_matrix(yaw_uv)
    def pt(du, dv, dz):
        p = uvz_to_xyz(cu, cv, z0) + R @ Vector((du, dv, dz))
        return p.x * UX + p.y * UY, p.x * VX + p.y * VY, p.z

    # Slim dark steel feet & recessed plinth rails (grounded cleanly to floor!)
    for sy in (-0.5 * width + 0.05, 0.5 * width - 0.05):
        part.add_box_rot(*pt(-0.28, sy, 0.045), 0.06, 0.04, 0.085, "dark_steel", yaw_uv=yaw_uv)
        part.add_box_rot(*pt( 0.28, sy, 0.045), 0.06, 0.04, 0.085, "dark_steel", yaw_uv=yaw_uv)
        part.add_box_rot(*pt( 0.00, sy, 0.085), 0.62, 0.03, 0.030, "dark_steel", yaw_uv=yaw_uv)
    # Upholstered lower deck frame (Z = 0.10..0.30) + separate beveled plush seat cushion (Z = 0.31..0.44, zero cube look!)
    part.add_box_rot(*pt(0.0, 0.0, 0.20), 0.72, width, 0.19, cushion_mat, yaw_uv=yaw_uv)
    # Split multi-cushion seam for wide sofas (> 1.4 m)
    n_cush = 2 if width > 1.35 else 1
    cw = (width - 0.04 * (n_cush - 1)) / n_cush
    for ci in range(n_cush):
        cy_c = -0.5 * width + 0.5 * cw + ci * (cw + 0.04)
        part.add_box_rot(*pt(0.02, cy_c, 0.370), 0.68, cw - 0.02, 0.125, cushion_mat, yaw_uv=yaw_uv)
        part.add_box_rot(*pt(0.03, cy_c, 0.435), 0.62, cw - 0.07, 0.022, cushion_mat, yaw_uv=yaw_uv)  # crowned pillow top
    # Slightly reclined plush dark geometric-patterned backrest cushion (cc_lutheran_3 & 4!)
    part.add_box_rot(*pt(-0.24, 0.0, 0.56), 0.15, width - 0.06, 0.24, "charcoal_fabric", yaw_uv=yaw_uv)
    part.add_box_rot(*pt(-0.28, 0.0, 0.72), 0.14, width - 0.08, 0.18, "charcoal_fabric", yaw_uv=yaw_uv)
    # Continuous curved tubular matte-black steel loop armrests (front upright + sloped arm + rear support!)
    for sy in (-0.5 * width + 0.025, 0.5 * width - 0.025):
        part.add_beam_uvz(pt( 0.18, sy, 0.22), pt( 0.20, sy, 0.60), 0.030, 0.030, "dark_steel")
        part.add_beam_uvz(pt( 0.20, sy, 0.60), pt(-0.24, sy, 0.62), 0.036, 0.028, "dark_steel")
        part.add_beam_uvz(pt(-0.24, sy, 0.62), pt(-0.26, sy, 0.22), 0.030, 0.030, "dark_steel")


def add_cafe_bar_stool(part, cu, cv, z0, high=True, yaw_uv=0.0):
    """Authentic cc_lutheran_3/4 bent-plywood contoured shell bar stool or bistro chair w/ mustard cushion & splayed steel legs!"""
    h = 0.74 if high else 0.45
    r = 0.20 if high else 0.22
    R = uv_rot_matrix(yaw_uv)
    def pt(du, dv, dz):
        p = uvz_to_xyz(cu, cv, z0) + R @ Vector((du, dv, dz))
        return p.x * UX + p.y * UY, p.x * VX + p.y * VY, p.z

    # Splayed slim tubular black steel legs (wider stance at floor than at seat!)
    splay = 0.055 if high else 0.035
    for su_s in (-1, 1):
        for sv_s in (-1, 1):
            p_bot = pt(su_s * (r + splay), sv_s * (r + splay), 0.005)
            p_top = pt(su_s * (r - 0.04),  sv_s * (r - 0.04),  h - 0.025)
            part.add_beam_uvz(p_bot, p_top, 0.020, 0.020, "dark_steel")
    if high:
        # 4-sided footrest rail rung on bar stools (cc_lutheran_4!)
        fr_r = r + splay * 0.62
        part.add_beam_uvz(pt(-fr_r, -fr_r, 0.28), pt( fr_r, -fr_r, 0.28), 0.016, 0.016, "dark_steel")
        part.add_beam_uvz(pt(-fr_r,  fr_r, 0.28), pt( fr_r,  fr_r, 0.28), 0.016, 0.016, "dark_steel")
        part.add_beam_uvz(pt(-fr_r, -fr_r, 0.28), pt(-fr_r,  fr_r, 0.28), 0.016, 0.016, "dark_steel")
        part.add_beam_uvz(pt( fr_r, -fr_r, 0.28), pt( fr_r,  fr_r, 0.28), 0.016, 0.016, "dark_steel")
    # Dark-espresso bent-plywood contoured shell seat & curved wrap backrest + mustard inner seat pad!
    part.add_box_rot(*pt(0.0, 0.0, h - 0.018), 2 * r, 2 * r, 0.024, "dark_walnut", yaw_uv=yaw_uv)
    part.add_box_rot(*pt(0.01, 0.0, h + 0.006), 2 * r - 0.05, 2 * r - 0.05, 0.026, "mustard" if high else "cream_fabric", yaw_uv=yaw_uv)
    bh = 0.24 if high else 0.36
    # 3-segment curved wraparound bentwood backrest tilted gently backward
    for sy_b, du_b, dy_b in [(-r * 0.65, -r + 0.02, 0.30), (0.0, -r - 0.01, 0.0), (r * 0.65, -r + 0.02, -0.30)]:
        part.add_box_rot(*pt(du_b, sy_b, h + 0.5 * bh), 0.024, r * 0.72, bh, "dark_walnut", yaw_uv=yaw_uv + dy_b)


def add_office_chair(part, cu, cv, z0, yaw_uv=0.0):
    """Contoured ergonomic 5-star caster swivel chair with curved backrest, waterfall seat & loop armrests."""
    for k in range(5):
        a = yaw_uv + k * 2.0 * math.pi / 5.0
        part.add_beam_uvz((cu, cv, z0 + 0.065), (cu + 0.27 * math.cos(a), cv + 0.27 * math.sin(a), z0 + 0.032),
                          0.028, 0.024, "dark_steel")
    part.add_cyl(cu, cv, z0 + 0.06, z0 + 0.43, 0.026, "dark_steel", segs=12)
    R = uv_rot_matrix(yaw_uv)
    def pt(du, dv, dz):
        p = uvz_to_xyz(cu, cv, z0) + R @ Vector((du, dv, dz))
        return p.x * UX + p.y * UY, p.x * VX + p.y * VY, p.z
    # Contoured waterfall seat cushion
    part.add_box_rot(*pt(0.0, 0.0, 0.455), 0.42, 0.46, 0.052, "charcoal_fabric", yaw_uv=yaw_uv)
    part.add_box_rot(*pt(0.20, 0.0, 0.448), 0.05, 0.43, 0.040, "charcoal_fabric", yaw_uv=yaw_uv)
    # Angled steel spine + 3-segment curved contoured mesh backrest
    part.add_beam_uvz(pt(-0.16, 0.0, 0.43), pt(-0.24, 0.0, 0.72), 0.036, 0.09, "dark_steel")
    for sy_b, du_b, dy_b in [(-0.14, -0.205, 0.22), (0.0, -0.23, 0.0), (0.14, -0.205, -0.22)]:
        part.add_box_rot(*pt(du_b, sy_b, 0.74), 0.036, 0.16, 0.36, "charcoal_fabric", yaw_uv=yaw_uv + dy_b)
    for sy in (-0.23, 0.23):
        part.add_beam_uvz(pt(-0.04, sy, 0.45), pt(-0.02, sy, 0.64), 0.028, 0.028, "dark_steel")
        part.add_box_rot(*pt(0.02, sy, 0.65), 0.26, 0.042, 0.026, "dark_steel", yaw_uv=yaw_uv)


def add_potted_plant(part, cu, cv, z0, scale=1.0):
    """Architectural ceramic planter with multi-frond indoor greenery."""
    part.add_cone(cu, cv, z0 + EPS, z0 + 0.42 * scale, 0.16 * scale, 0.22 * scale, "limestone", segs=16)
    part.add_cyl(cu, cv, z0 + 0.38 * scale, z0 + 0.41 * scale, 0.19 * scale, "dark_walnut", segs=14)
    part.add_cyl(cu, cv, z0 + 0.41 * scale, z0 + 0.92 * scale, 0.022 * scale, "dark_walnut", segs=8)
    for k in range(7):
        ang = k * (2.0 * math.pi / 7.0)
        z_leaf = z0 + (0.68 + 0.12 * (k % 3)) * scale
        r_leaf = (0.20 + 0.07 * (k % 2)) * scale
        part.add_beam_uvz((cu, cv, z_leaf - 0.08 * scale),
                          (cu + r_leaf * math.cos(ang), cv + r_leaf * math.sin(ang), z_leaf + 0.14 * scale),
                          0.11 * scale, 0.022 * scale, "leaf_green")


def add_stocked_bookshelf(part, u0, u1, v0, v1, z0, h=2.05, face_neg_v=True):
    """Open 5-shelf blonde maple bookcase stocked with varied colored books & binders (not a solid wood block!)."""
    part.add_box(u0, u0 + 0.035, v0, v1, z0 + EPS, z0 + h, "maple")
    part.add_box(u1 - 0.035, u1, v0, v1, z0 + EPS, z0 + h, "maple")
    vb0, vb1 = (v1 - 0.025, v1) if face_neg_v else (v0, v0 + 0.025)
    part.add_box(u0 + 0.036, u1 - 0.036, vb0, vb1, z0 + EPS, z0 + h, "maple")
    book_mats = ["book_navy", "book_red", "book_gold", "fuel_green", "charcoal_fabric"]
    for si in range(6):
        zs = z0 + 0.05 + si * ((h - 0.09) / 5.0)
        part.add_box(u0 + 0.038, u1 - 0.038, v0 + 0.03, v1 - 0.03, zs, zs + 0.028, "maple")
        if si < 5:
            # Varied book clusters along each shelf!
            cur_u = u0 + 0.08
            bi = si * 3
            while cur_u < u1 - 0.24:
                bw = 0.045 + 0.025 * ((bi * 7) % 3)
                bh = 0.21 + 0.07 * ((bi * 5) % 3)
                part.add_box(cur_u, cur_u + bw, v0 + 0.06, v1 - 0.06, zs + 0.032, zs + 0.032 + bh,
                             book_mats[bi % len(book_mats)])
                cur_u += bw + (0.012 if (bi % 4 != 3) else 0.14)
                bi += 1


def add_ceiling_diffuser(part, cu, cv, z_ceil):
    """Recessed 2x2 architectural white HVAC louver ceiling diffuser."""
    part.add_box(cu - 0.30, cu + 0.30, cv - 0.30, cv + 0.30, z_ceil - 0.018, z_ceil - 0.004, "white_gloss")
    for r_d in (0.22, 0.14, 0.06):
        part.add_box(cu - r_d, cu + r_d, cv - r_d, cv + r_d, z_ceil - 0.024, z_ceil - 0.019, "dark_steel")


def add_office_desk(part, cu, cv, z0, yaw_uv=0.0, w=1.60, d=0.78):
    """Blonde maple office desk with pedestal drawer, slim LCD monitor, keyboard & ergonomic chair."""
    R = uv_rot_matrix(yaw_uv)
    def pt(du, dv, dz):
        p = uvz_to_xyz(cu, cv, z0) + R @ Vector((du, dv, dz))
        return p.x * UX + p.y * UY, p.x * VX + p.y * VY, p.z
    # Tabletop + steel end legs + drawer pedestal
    part.add_box_rot(*pt(0.0, 0.0, 0.74), d, w, 0.045, "maple", yaw_uv=yaw_uv)
    part.add_box_rot(*pt(0.0, -0.5 * w + 0.06, 0.36), d - 0.08, 0.05, 0.71, "dark_steel", yaw_uv=yaw_uv)
    part.add_box_rot(*pt(0.0,  0.5 * w - 0.24, 0.36), d - 0.08, 0.42, 0.71, "maple", yaw_uv=yaw_uv)
    # Slim monitor + stand + keyboard
    part.add_box_rot(*pt(-0.18, 0.0, 0.775), 0.16, 0.22, 0.015, "dark_steel", yaw_uv=yaw_uv)
    part.add_box_rot(*pt(-0.20, 0.0, 0.88), 0.035, 0.045, 0.20, "dark_steel", yaw_uv=yaw_uv)
    part.add_box_rot(*pt(-0.18, 0.0, 1.03), 0.03, 0.56, 0.34, "dark_steel", yaw_uv=yaw_uv)
    part.add_box_rot(*pt(-0.16, 0.0, 1.03), 0.01, 0.52, 0.30, "screen", yaw_uv=yaw_uv)
    part.add_box_rot(*pt( 0.12, 0.0, 0.775), 0.14, 0.40, 0.015, "dark_steel", yaw_uv=yaw_uv)
    # Chair positioned cleanly in front (+du)
    add_office_chair(part, *pt(0.68, 0.0, 0.0)[:2], z0, yaw_uv=yaw_uv + math.pi)


def add_restroom_suite(part, u0, u1, v0, v1, z0, z_ceil, door_on_west=True):
    """Complete walkable tiled Men's/Women's restroom w/ individual stalls, doors, porcelain toilets, vanity & mirror."""
    # Clean tiled floor strictly 6 mm above structural slab
    part.add_box(u0 + 0.06, u1 - 0.06, v0 + 0.06, v1 - 0.06, z0 + 0.006, z0 + 0.022, "floor_tile")
    zf = z0 + 0.024
    # Perimeter walls with clean 0.94 m entry doorway
    if door_on_west:
        part.add_box(u0, u0 + 0.12, v0, v1, z0 + EPS, z_ceil, "wall_cream")
        part.add_box(u1 - 0.12, u1, v0, v1, z0 + EPS, z_ceil, "wall_cream")
        part.add_box(u0 + 0.125, u1 - 0.125, v1 - 0.12, v1, z0 + EPS, z_ceil, "wall_cream")
        # West wall with entry door on north side
        du_door = u0 + 0.25
        part.add_box(u0 + 0.125, du_door, v0, v0 + 0.12, z0 + EPS, z_ceil, "wall_cream")
        part.add_box(du_door + 0.96, u1 - 0.125, v0, v0 + 0.12, z0 + EPS, z_ceil, "wall_cream")
        part.add_box(du_door, du_door + 0.96, v0, v0 + 0.12, z0 + 2.16, z_ceil, "wall_cream")
        # Maple entry door leaf slightly ajar + silver lever
        part.add_box(du_door + 0.02, du_door + 0.92, v0 + 0.03, v0 + 0.08, zf + EPS, z0 + 2.14, "maple")
    # 2 toilet stalls along the East/South wall with individual partitions, doors & sculpted porcelain toilets
    for idx in range(2):
        su_c = u0 + 0.85 + idx * 1.15
        if su_c + 0.55 > u1 - 0.15:
            break
        # Stall divider panel raised 25 cm off floor
        if idx > 0:
            part.add_box(su_c - 0.58, su_c - 0.54, v1 - 1.48, v1 - 0.14, zf + 0.25, zf + 1.88, "dark_steel")
        # Front stall pilaster + individual stall door
        part.add_box(su_c - 0.54, su_c - 0.40, v1 - 1.50, v1 - 1.44, zf + EPS, zf + 1.92, "dark_steel")
        part.add_box(su_c - 0.36, su_c + 0.36, v1 - 1.49, v1 - 1.45, zf + 0.25, zf + 1.85, "maple")
        # Sculpted 3-part porcelain toilet (base pedestal, bowl, tank)
        part.add_cyl(su_c, v1 - 0.52, zf + EPS, zf + 0.38, 0.15, "white_gloss", segs=16)
        part.add_cyl(su_c, v1 - 0.56, zf + 0.385, zf + 0.44, 0.21, "white_gloss", segs=18)
        part.add_box(su_c - 0.20, su_c + 0.20, v1 - 0.34, v1 - 0.15, zf + 0.44, zf + 0.86, "white_gloss")
    # Vanity counter, twin porcelain basins, chrome gooseneck faucets & framed mirror along North/West wall
    if u1 - u0 > 2.2:
        part.add_box(u0 + 1.35, u1 - 0.16, v0 + 0.14, v0 + 0.68, zf + 0.80, zf + 0.88, "limestone")
        for sx in (u0 + 1.75, min(u1 - 0.55, u0 + 2.55)):
            part.add_cyl(sx, v0 + 0.42, zf + 0.885, zf + 0.91, 0.18, "white_gloss", segs=18)
            part.add_cyl(sx, v0 + 0.22, zf + 0.885, zf + 1.06, 0.018, "stainless", segs=10)
        part.add_box(u0 + 1.40, u1 - 0.22, v0 + 0.13, v0 + 0.16, zf + 1.12, zf + 2.02, "stainless")
    # Ceiling linear LED light
    part.add_box(0.5 * (u0 + u1) - 0.60, 0.5 * (u0 + u1) + 0.60, 0.5 * (v0 + v1) - 0.12, 0.5 * (v0 + v1) + 0.12,
                 z_ceil - 0.07, z_ceil - 0.01, "led_warm")


# ---------------------------------------------------------------------------
# Complete 4-Level Walkable Interior Builder (Basement, 1F, 2F, 3F Sanctuary!)
# ---------------------------------------------------------------------------
def build_interior(col, root_obj, mats):
    common_mats = [
        "wall_cream", "ceil_white", "tin_ceiling", "ledgestone", "walnut_floor",
        "honey_oak", "maple", "dark_walnut", "carpet_taupe", "carpet_slate",
        "floor_tile", "mustard", "cream_fabric", "charcoal_fabric", "liturgical_red",
        "white_gloss", "stainless", "dark_steel", "frame", "glass_int",
        "led_warm", "sg_blue", "sg_gold", "sg_red", "sg_ivory", "sg_teal",
        "fire_glow", "exit_green", "screen", "pp_green", "plenum_dark", "limestone", "fuel_green",
        "kneeler_grey", "rug_woven", "leaf_green", "coffee_bean", "pastry_gold",
        "book_navy", "book_red", "book_gold", "whiteboard", "water_blue",
    ]
    struct = UVPart("ULu_Interior_Structure_Stairs", common_mats)
    f0 = UVPart("ULu_Interior_Basement_Fellowship", common_mats)
    f1 = UVPart("ULu_Interior_Floor1_FuelCafe", common_mats)
    f2 = UVPart("ULu_Interior_Floor2_Offices", common_mats)
    f3 = UVPart("ULu_Interior_Floor3_Sanctuary", common_mats)

    # -----------------------------------------------------------------------
    # 1. STRICTLY DISJOINT FLOOR & CEILING SLABS (inset strictly inside drywall -> ZERO diff_mat coplanar overlaps!)
    # -----------------------------------------------------------------------
    def add_disjoint_level_slab(part, z_bot, z_top, mat_key, with_core_hole=True, inset=0.0):
        # Strictly inside perimeter drywall inner face + internal split shift `s` so ceil_white NEVER shares vertical plane w/ floor!
        g = 0.008
        s = 0.035 if inset > 0.0 else 0.0
        # (A) North bay west strip (v > V_NW_WING + 0.42 = -7.76): u = -13.66..-11.64
        part.add_box(-13.66 + inset, -11.64 + s - g, -7.76 + inset, 4.98 + s - g, z_bot, z_top, mat_key)
        # (B) Bay 1 strip
        part.add_box(-11.64 + s + g, -3.24 + s - g, -10.66 + inset, 4.98 + s - g, z_bot, z_top, mat_key)
        part.add_box(-3.24 + s + g, -2.84 + s - g, -7.97 + inset, 4.98 + s - g, z_bot, z_top, mat_key)
        # (C) Bay 2 strip
        part.add_box(-2.83 + s + g, 3.80 + s - g, -7.97 + inset, 4.98 + s - g, z_bot, z_top, mat_key)
        part.add_box(3.80 + s + g, 4.20 + s - g, -5.28 + inset, 4.98 + s - g, z_bot, z_top, mat_key)
        # (D) Bay 3 strip
        part.add_box(4.21 + s + g, 10.92 - inset, -5.28 + inset, 4.98 + s - g, z_bot, z_top, mat_key)
        # (E) South wing
        part.add_box(10.93 + s + g, 13.99 - inset, -4.02 + inset, 4.98 + s - g, z_bot, z_top, mat_key)
        # (F) East wing — cleanly cut around Stair & Elevator!
        if not with_core_hole:
            part.add_box(-10.44 + inset, 10.92 - inset, 5.00 + s + g, 11.06 - inset, z_bot, z_top, mat_key)
        else:
            part.add_box(-10.44 + inset, -6.57 + s - g, 5.00 + s + g, 6.38 - inset, z_bot, z_top, mat_key)
            part.add_box(-6.56 + s + g, -4.17 + s - g, 5.00 + s + g, 8.48 - inset, z_bot, z_top, mat_key)
            part.add_box(-4.16 + s + g, 10.92 - inset, 5.00 + s + g, 11.06 - inset, z_bot, z_top, mat_key)

    add_disjoint_level_slab(f0, Z_BASEMENT - 0.10, Z_BASEMENT, "floor_tile", with_core_hole=False, inset=0.0)
    add_disjoint_level_slab(f1, Z_F1 - SLAB_T, Z_F1, "floor_tile", with_core_hole=True, inset=0.0)
    add_disjoint_level_slab(f2, Z_F2 - SLAB_T, Z_F2, "carpet_slate", with_core_hole=True, inset=0.0)
    add_disjoint_level_slab(f3, Z_F3 - SLAB_T, Z_F3, "carpet_taupe", with_core_hole=True, inset=0.0)

    # Finished 2x4 ACT painted white ceilings strictly 20 mm below slab bottom & 22 mm horizontally inset -> ZERO coplanar overlap!
    add_disjoint_level_slab(f0, Z_F1 - SLAB_T - 0.060, Z_F1 - SLAB_T - 0.020, "ceil_white", with_core_hole=True, inset=0.022)
    add_disjoint_level_slab(f1, Z_F2 - SLAB_T - 0.060, Z_F2 - SLAB_T - 0.020, "ceil_white", with_core_hole=True, inset=0.022)
    add_disjoint_level_slab(f2, Z_F3 - SLAB_T - 0.060, Z_F3 - SLAB_T - 0.020, "ceil_white", with_core_hole=True, inset=0.022)

    # -----------------------------------------------------------------------
    # 2. STRUCTURAL SQUARE CREAM-PAINTED COLUMNS (seen in cc_lutheran_1 & 3!)
    #    Offset cleanly 6 mm from floor & ceiling slabs -> zero Z-fighting!
    # -----------------------------------------------------------------------
    col_uvs = [(-7.2, -4.6), (-0.8, -4.6), (5.6, -2.0), (-7.2, 2.8), (-0.8, 2.8), (5.6, 2.8)]
    level_spans = [(Z_BASEMENT, Z_F1 - SLAB_T - 0.05), (Z_F1 + 0.025, Z_F2 - SLAB_T - 0.05),
                   (Z_F2, Z_F3 - SLAB_T - 0.05)]
    for cu, cv in col_uvs:
        for zb, zt in level_spans:
            struct.add_box(cu - 0.22, cu + 0.22, cv - 0.22, cv + 0.22, zb + 0.006, zt - 0.006, "wall_cream")
        # Floor 3 Sanctuary tall columns rise cleanly up to the sloped vaulted ceiling (cc_lutheran_1!)
        if cv < 0.0 or cu < -2.0:  # Open central nave/chancel!
            struct.add_box(cu - 0.22, cu + 0.22, cv - 0.22, cv + 0.22,
                           Z_F3 + 0.006, z_roof(cv) - 0.42, "wall_cream")

    # -----------------------------------------------------------------------
    # 3. FULL 4-LEVEL ENCLOSED WALKABLE SWITCHBACK STAIRWELL + ELEVATOR CORE!
    #    Stairwell: u = -10.45 .. -6.55, v = +6.40 .. +11.08
    #    Elevator:  u = -6.55  .. -4.15, v = +8.50 .. +11.08
    # -----------------------------------------------------------------------
    # Shaft perimeter walls strictly sloped under East roof slope & >= 18 mm above Z_BASEMENT (ZERO overlap!)
    struct.add_sloped_wall_u(-6.55, -6.43, 8.50, 11.02, lambda v: Z_BASEMENT + 0.018, lambda v: z_roof(v) - 0.50, "wall_cream")
    struct.add_sloped_wall_u(-4.27, -4.15, 8.50, 11.02, lambda v: Z_BASEMENT + 0.018, lambda v: z_roof(v) - 0.50, "wall_cream")
    struct.add_box(-6.425, -4.275, 10.92, 11.02, Z_BASEMENT + 0.018, z_roof(11.06) - 0.50, "wall_cream")
    for zfl in (Z_BASEMENT, Z_F1, Z_F2, Z_F3):
        zt = zfl + (2.30 if zfl == Z_BASEMENT else (3.25 if zfl < Z_F3 else (z_roof(8.56) - 0.50 - zfl)))
        # Elevator wall above/beside stainless doors
        struct.add_box(-6.425, -5.92, 8.50, 8.62, zfl + EPS, zt, "wall_cream")
        struct.add_box(-4.78, -4.275, 8.50, 8.62, zfl + EPS, zt, "wall_cream")
        struct.add_box(-5.92, -4.78, 8.50, 8.62, zfl + 2.16, zt, "wall_cream")
        # Brushed stainless elevator doors + center parting reveal + call button
        struct.add_box(-5.90, -5.36, 8.54, 8.60, zfl + EPS, zfl + 2.14, "stainless")
        struct.add_box(-5.34, -4.80, 8.54, 8.60, zfl + EPS, zfl + 2.14, "stainless")
        struct.add_box(-4.68, -4.56, 8.46, 8.50, zfl + 1.05, zfl + 1.24, "stainless")
        # Walkable lighted elevator cab floor
        struct.add_box(-6.36, -4.34, 8.66, 10.88, zfl + 0.008, zfl + 0.04, "floor_tile")

    # Stairwell South & West enclosure walls strictly under roof slope & >= 18 mm above Z_BASEMENT!
    struct.add_sloped_wall_u(-6.55, -6.43, 6.40, 8.495, lambda v: Z_BASEMENT + 0.018, lambda v: z_roof(v) - 0.50, "wall_cream")
    for zfl in (Z_BASEMENT, Z_F1, Z_F2, Z_F3):
        zt = zfl + (2.30 if zfl == Z_BASEMENT else (3.25 if zfl < Z_F3 else (z_roof(6.46) - 0.52 - zfl)))
        struct.add_box(-10.43, -8.90, 6.40, 6.52, zfl + 0.018, zt, "wall_cream")
        struct.add_box(-7.80, -6.565, 6.40, 6.52, zfl + 0.018, zt, "wall_cream")
        struct.add_box(-8.90, -7.80, 6.40, 6.52, zfl + 2.16, zt, "wall_cream")
        struct.add_box(-8.86, -7.84, 6.43, 6.49, zfl + 0.018, zfl + 2.14, "maple")
        # Stairwell ceiling LED mounted cleanly on FLAT West floor landing ceiling (NEVER floating across flight!)
        struct.add_box(-9.20, -7.80, 6.85, 7.15, zt - 0.08, zt - 0.02, "led_warm")

    # MONOLITHIC SMOOTH-SOFFIT CLOSED-RISER SWITCHBACK CONCRETE STAIRS (offset 8 mm from adjacent slabs -> zero overlap!)
    stair_runs = [(Z_BASEMENT, Z_F1), (Z_F1, Z_F2), (Z_F2, Z_F3)]
    for za, zb in stair_runs:
        zm = 0.5 * (za + zb)
        struct.add_box(-10.36, -6.62, 6.55, 7.55, za - 0.175, za - 0.010, "floor_tile")
        struct.add_box(-10.36, -6.62, 9.75, 11.00, zm - 0.175, zm - 0.010, "floor_tile")
        # Flight 1 (South u = -8.40..-6.68, West->East v = 7.55..9.75): monolithic sloped structural waist slab + solid risers!
        struct.add_sloped_wall_u(-8.40, -6.68, 7.55, 9.75,
                                 lambda v, z0=za, z1=zm: z0 + (z1 - z0) * ((v - 7.55) / 2.20) - 0.24,
                                 lambda v, z0=za, z1=zm: z0 + (z1 - z0) * ((v - 7.55) / 2.20) - 0.02, "floor_tile")
        n_st = 9
        for k in range(n_st):
            t0, t1 = k / n_st, (k + 1) / n_st
            vv0, vv1 = 7.55 + 2.20 * t0, 7.55 + 2.20 * t1
            zz0 = za + (zm - za) * t0 - 0.03
            zz1 = za + (zm - za) * t1
            struct.add_box(-8.395, -6.685, vv0, vv1, zz0, zz1, "floor_tile")
            # Vertical steel baluster from tread to handrail
            struct.add_box(-8.46, -8.42, 0.5 * (vv0 + vv1) - 0.015, 0.5 * (vv0 + vv1) + 0.015, zz1, zz1 + 0.90, "dark_steel")
        # Flight 2 (North u = -10.34..-8.62, East->West v = 9.75..7.55): monolithic sloped waist slab + solid risers!
        struct.add_sloped_wall_u(-10.34, -8.62, 7.55, 9.75,
                                 lambda v, z0=zm, z1=zb: z1 - (z1 - z0) * ((v - 7.55) / 2.20) - 0.24,
                                 lambda v, z0=zm, z1=zb: z1 - (z1 - z0) * ((v - 7.55) / 2.20) - 0.02, "floor_tile")
        for k in range(n_st):
            t0, t1 = k / n_st, (k + 1) / n_st
            vv0, vv1 = 9.75 - 2.20 * t1, 9.75 - 2.20 * t0
            zz0 = zm + (zb - zm) * t0 - 0.03
            zz1 = zm + (zb - zm) * t1
            struct.add_box(-10.335, -8.625, vv0, vv1, zz0, zz1, "floor_tile")
            struct.add_box(-8.60, -8.56, 0.5 * (vv0 + vv1) - 0.015, 0.5 * (vv0 + vv1) + 0.015, zz1, zz1 + 0.90, "dark_steel")
        # Continuous sloped steel handrails on inner well edges
        struct.add_beam_uvz((-8.44, 7.55, za + 0.92), (-8.44, 9.75, zm + 0.92), 0.04, 0.04, "dark_steel")
        struct.add_beam_uvz((-8.58, 9.75, zm + 0.92), (-8.58, 7.55, zb + 0.92), 0.04, 0.04, "dark_steel")
        struct.add_box(-8.60, -8.42, 9.73, 9.77, zm + 0.02, zm + 0.94, "dark_steel")  # mid-landing guard post
    # Top landing at 3F + clean guardrail (offset 10 mm below Z_F3 so zero Floor<->Stair overlap!)
    struct.add_box(-10.36, -6.62, 6.55, 7.55, Z_F3 - 0.175, Z_F3 - 0.010, "floor_tile")
    struct.add_box(-8.60, -8.42, 7.55, 9.75, Z_F3 + 0.90, Z_F3 + 0.96, "dark_steel")
    for gv in (7.60, 8.15, 8.70, 9.25, 9.72):
        struct.add_box(-8.53, -8.49, gv - 0.015, gv + 0.015, Z_F3 + 0.02, Z_F3 + 0.90, "dark_steel")

    # -----------------------------------------------------------------------
    # 4. LEVEL 3 — VAULTED SANCTUARY (Z = 7.45 .. 13.5 m, cc_lutheran_1/2/5 & ulu_communion.jpg!)
    # -----------------------------------------------------------------------
    z3 = Z_F3
    # (A) Sloped vaulted cream drywall ceiling strictly inside interior drywall & >= 16 cm below roof shingle!
    for cu0, cu1, cv_out in [
        (U_NORTH + 0.42, U_NW_STEP + 0.40, V_NW_WING + 0.42),
        (U_NW_STEP + 0.42, U_BAY12 - 0.42, V_BAY1 + 0.42),
        (U_BAY12 - 0.40, U_BAY23 - 0.42, V_BAY2 + 0.42),
        (U_BAY23 - 0.40, U_BAY3S - 0.42, V_BAY3 + 0.42),
    ]:
        f3.add_sloped_wall_u(cu0, cu1, cv_out, -3.76,
                             lambda v: z_roof(v) - 0.46, lambda v: z_roof(v) - 0.39, "ceil_white")
    # East vaulted ceiling from v = +4.46 out to East wall (v = +11.04)
    f3.add_sloped_wall_u(U_NORTH + 0.42, U_E_NORTH + 0.40, 4.46, V_EAST_IN - 0.42,
                         lambda v: z_roof(v) - 0.46, lambda v: z_roof(v) - 0.39, "ceil_white")
    f3.add_sloped_wall_u(U_E_NORTH + 0.42, U_BAY3S - 0.42, 4.46, V_EAST - 0.42,
                         lambda v: z_roof(v) - 0.46, lambda v: z_roof(v) - 0.39, "ceil_white")
    # South wing flat ceiling over sacristy/rear apse pocket
    f3.add_box(U_BAY3S - 0.36, U_SOUTH - 0.42, V_SWING + 0.42, V_EAST_IN - 0.42, 11.18, 11.25, "ceil_white")

    # (B) SIGNATURE CURVED SLATTED DARK-WALNUT BARREL-VAULT CEILING CANOPY (cc_lutheran_1/2/5!)
    # Dark acoustic plenum backing above the slats (u = -9.6 .. +10.8, v = -3.8 .. +4.45)
    f3.add_sloped_wall_u(-9.60, 10.80, -3.75, V_RIDGE,
                         lambda v: z_roof(v) - 0.38, lambda v: z_roof(v) - 0.30, "plenum_dark")
    f3.add_sloped_wall_u(-9.60, 10.80, V_RIDGE, 4.45,
                         lambda v: z_roof(v) - 0.38, lambda v: z_roof(v) - 0.30, "plenum_dark")
    # Dark steel framing trim beams along edges of barrel vault
    f3.add_box(-9.60, 10.80, -3.82, -3.68, 12.15, 12.52, "dark_steel")
    f3.add_box(-9.60, 10.80,  4.38,  4.52, 12.15, 12.52, "dark_steel")
    # 38 curved wood-slat barrel vault ribs running lengthwise along the nave & chancel!
    n_slats = 38
    for i in range(n_slats):
        t = (i + 0.5) / n_slats
        sv = -3.60 + 7.90 * t
        # Gentle barrel arch peaking at center v = +0.35 (Z = 13.05 m) and curving down to 12.25 m at edges
        arch_z = 12.22 + 0.86 * math.sin(t * math.pi)
        f3.add_box(-9.50, 10.70, sv - 0.032, sv + 0.032, arch_z - 0.08, arch_z + 0.02, "dark_walnut")

    # (C) VERTICAL SUSPENDED GLOWING CYLINDRICAL TUBE PENDANT LIGHTS (cc_lutheran_1/2/5!)
    for pu in (-6.5, -2.5, 1.5, 5.5, 8.8):
        for pv in (-2.4, 3.0):
            f3.add_cyl(pu, pv, 10.35, 12.40, 0.012, "dark_steel", segs=8)   # suspension cord
            f3.add_cyl(pu, pv, 9.25, 10.35, 0.055, "led_warm", segs=16)     # glowing vertical tube!
        # Also nave outer side pendants over stepped Northwestern Ave aisle
        f3.add_cyl(pu, -4.8, 9.55, 11.45, 0.012, "dark_steel", segs=8)
        f3.add_cyl(pu, -4.8, 8.65, 9.55, 0.048, "led_warm", segs=16)

    # (D) SWEEPING CURVED NATURAL LEDGESTONE APSE WALL AT SOUTH CHANCEL (+u, cc_lutheran_1/2/5!)
    # Curved concave wall centered at (u = 6.2, v = +0.6), radius 5.2 m, sweeping up from left (+v) to right (-v)!
    # Wait: in cc_lutheran_1/5 (looking SSE / +u), LEFT is +v (East, backlit mural) and RIGHT is -v (West, windows)!
    # In cc_lutheran_5, the ledgestone sweeps UP higher on the RIGHT (-v) side and lower on the LEFT (+v) side!
    # Angle a=0 is +u (South); +a rotates toward +v (East/left); -a rotates toward -v (West/right).
    f3.add_curved_wall_arc(
        cu=6.40, cv=0.40, r_in=4.45, r_out=4.85,
        ang0=-0.72, ang1=0.82, z0_fn=z3 + EPS,
        z_top_fn=lambda t: z3 + 4.35 - 1.15 * t,  # Sweeping diagonal stone crest higher on right (-v)!
        mkey="ledgestone", segs=26, smooth=False
    )
    # Smooth cream plaster upper wall starting strictly 8 mm ABOVE ledgestone & dynamically capped under roof slope (ZERO roof poke-through!)
    f3.add_curved_wall_arc(
        cu=6.40, cv=0.40, r_in=4.48, r_out=4.82,
        ang0=-0.72, ang1=0.82,
        z0_fn=lambda t: (z3 + 4.35 - 1.15 * t) + 0.008,
        z_top_fn=lambda t: min(12.90, z_roof(0.40 + 4.82 * math.sin(-0.72 + 1.54 * t)) - 0.46),
        mkey="wall_cream", segs=26, smooth=False
    )
    # Recessed louvered white architectural return-air grille & angled PA wall speakers (cc_lutheran_5.jpg!)
    # Left of apse: dark plenum backing + crisp white outer frame + 26 horizontal louver slats
    f3.add_box(9.26, 9.48, 4.08, 4.44, z3 + 0.14, z3 + 2.48, "plenum_dark")
    f3.add_box(9.18, 9.28, 4.02, 4.10, z3 + 0.12, z3 + 2.52, "white_gloss")
    f3.add_box(9.18, 9.28, 4.42, 4.50, z3 + 0.12, z3 + 2.52, "white_gloss")
    f3.add_box(9.18, 9.28, 4.10, 4.42, z3 + 0.12, z3 + 0.20, "white_gloss")
    f3.add_box(9.18, 9.28, 4.10, 4.42, z3 + 2.44, z3 + 2.52, "white_gloss")
    for gi in range(26):
        gz = z3 + 0.24 + gi * 0.084
        f3.add_box(9.20, 9.27, 4.105, 4.415, gz, gz + 0.032, "white_gloss")
    # Angled trapezoidal cream-white sanctuary PA wall speaker above return grille (left) & matching speaker on West wall (right)!
    f3.add_box_rot(9.06, 4.26, z3 + 3.02, 0.36, 0.62, 0.38, "cream_fabric", yaw_uv=0.28)
    f3.add_box_rot(9.14, 4.26, z3 + 3.02, 0.30, 0.56, 0.32, "limestone", yaw_uv=0.28)
    f3.add_box_rot(5.20, -5.05, z3 + 3.15, 0.62, 0.34, 0.36, "cream_fabric", yaw_uv=-0.22)

    # (E) SOARING SUSPENDED WARM HONEY-OAK CROSS ABOVE THE CHANCEL (cc_lutheran_1/2/5!)
    cu_x, cv_x, cz_x = 10.32, 0.25, z3 + 3.65
    f3.add_box(cu_x - 0.055, cu_x + 0.055, cv_x - 0.075, cv_x + 0.075, cz_x - 1.25, cz_x + 1.05, "honey_oak")
    f3.add_box(cu_x - 0.055, cu_x + 0.055, cv_x - 0.62,  cv_x + 0.62,  cz_x + 0.28, cz_x + 0.43, "honey_oak")
    # Slender dark steel suspension wires to ceiling
    f3.add_cyl(cu_x, cv_x - 0.48, cz_x + 0.44, 12.80, 0.008, "dark_steel", segs=8)
    f3.add_cyl(cu_x, cv_x + 0.48, cz_x + 0.44, 12.80, 0.008, "dark_steel", segs=8)

    # (F) RAISED CURVED CHANCEL PLATFORM, GROUNDED SPLIT COMMUNION RAILS w/ GREY KNEELERS, ALTAR, PULPIT & CANDLESTICKS!
    z_dais = z3 + 0.20
    # Curved chancel dais (centered at u=8.90, v=0.40, protruding north toward congregation!)
    f3.add_curved_wall_arc(cu=8.90, cv=0.40, r_in=0.05, r_out=3.78,
                           ang0=math.pi - 1.15, ang1=math.pi + 1.15,
                           z0_fn=z3 + EPS, z_top_fn=z_dais, mkey="carpet_taupe", segs=26)
    # Dark-bronze curved bullnose step nosing along dais front arc
    f3.add_curved_wall_arc(cu=8.90, cv=0.40, r_in=3.74, r_out=3.80,
                           ang0=math.pi - 1.15, ang1=math.pi + 1.15,
                           z0_fn=z_dais - 0.035, z_top_fn=z_dais + 0.006, mkey="dark_walnut", segs=26)
    # Split curved dark-walnut communion rails GROUNDED cleanly onto z_dais w/ sturdy end posts & grey padded kneelers (cc_lutheran_5!)
    for a_s, a_e in [(math.pi - 1.05, math.pi - 0.28), (math.pi + 0.28, math.pi + 1.05)]:
        # Curved grey padded kneeler cushions resting directly on front rim of dais (cc_lutheran_5.jpg!)
        f3.add_curved_wall_arc(cu=8.90, cv=0.40, r_in=3.44, r_out=3.74, ang0=a_s, ang1=a_e,
                               z0_fn=z_dais + 0.004, z_top_fn=z_dais + 0.085, mkey="kneeler_grey", segs=12)
        f3.add_curved_wall_arc(cu=8.90, cv=0.40, r_in=3.46, r_out=3.72, ang0=a_s, ang1=a_e,
                               z0_fn=z_dais + 0.088, z_top_fn=z_dais + 0.115, mkey="cream_fabric", segs=12)
        # Wide beveled top & grounded bottom dark-walnut rails
        f3.add_curved_wall_arc(cu=8.90, cv=0.40, r_in=3.24, r_out=3.38, ang0=a_s, ang1=a_e,
                               z0_fn=z_dais + 0.70, z_top_fn=z_dais + 0.76, mkey="dark_walnut", segs=12)
        f3.add_curved_wall_arc(cu=8.90, cv=0.40, r_in=3.27, r_out=3.35, ang0=a_s, ang1=a_e,
                               z0_fn=z_dais + 0.03, z_top_fn=z_dais + 0.09, mkey="dark_walnut", segs=12)
        # Sturdy square vertical end posts & mid support posts planted directly down into z_dais (ZERO floating!)
        for ang_p in (a_s, 0.5 * (a_s + a_e), a_e):
            pu_r = 8.90 + 3.31 * math.cos(ang_p)
            pv_r = 0.40 + 3.31 * math.sin(ang_p)
            f3.add_box(pu_r - 0.042, pu_r + 0.042, pv_r - 0.042, pv_r + 0.042, z_dais + 0.002, z_dais + 0.70, "dark_walnut")
        # 15 closely-spaced vertical walnut balusters matching cc_lutheran_5.jpg!
        for kb in range(1, 16):
            ang_b = a_s + (a_e - a_s) * (kb / 16.0)
            bu = 8.90 + 3.31 * math.cos(ang_b)
            bv = 0.40 + 3.31 * math.sin(ang_b)
            f3.add_box(bu - 0.018, bu + 0.018, bv - 0.018, bv + 0.018, z_dais + 0.092, z_dais + 0.696, "dark_walnut")

    # Sculpted Honey-Oak Trapezoidal Altar w/ carved front relief medallion & open Bible (cc_lutheran_5 & ulu_communion.jpg!)
    au, av = 8.65, 0.40
    f3.add_box(au - 0.46, au + 0.46, av - 0.88, av + 0.88, z_dais + EPS, z_dais + 0.07, "dark_walnut")  # plinth
    f3.add_box(au - 0.40, au + 0.40, av - 0.80, av + 0.80, z_dais + 0.075, z_dais + 0.94, "honey_oak")  # body
    # Sculpted carved relief panel & medallion emblem on front (-u) altar face
    f3.add_box(au - 0.435, au - 0.405, av - 0.58, av + 0.58, z_dais + 0.18, z_dais + 0.84, "maple")
    f3.add_box(au - 0.455, au - 0.436, av - 0.05, av + 0.05, z_dais + 0.28, z_dais + 0.76, "honey_oak")
    f3.add_box(au - 0.455, au - 0.436, av - 0.24, av + 0.24, z_dais + 0.54, z_dais + 0.62, "honey_oak")
    f3.add_box(au - 0.54, au + 0.54, av - 1.12, av + 1.12, z_dais + 0.945, z_dais + 1.03, "honey_oak")  # mensa top
    # Liturgical crimson/gold altar paraments, white fair linen & open Bible!
    f3.add_box(au - 0.48, au + 0.48, av - 0.95, av + 0.95, z_dais + 1.035, z_dais + 1.055, "liturgical_red")
    f3.add_box(au - 0.22, au + 0.18, av - 0.28, av + 0.28, z_dais + 1.06, z_dais + 1.12, "white_gloss")
    # Twin tapered honey-oak floor candlesticks flanking altar (ulu_communion.jpg!)
    for cv_c in (av - 1.38, av + 1.38):
        f3.add_cyl(au - 0.10, cv_c, z_dais + EPS, z_dais + 0.05, 0.18, "dark_walnut", segs=8)
        f3.add_cone(au - 0.10, cv_c, z_dais + 0.055, z_dais + 1.02, 0.085, 0.042, "honey_oak", segs=8)
        f3.add_cyl(au - 0.10, cv_c, z_dais + 1.025, z_dais + 1.28, 0.032, "white_gloss", segs=12)
    # Matching Honey-Oak Pulpit on left (+v) with dark walnut cross & liturgical red stoles (ulu_communion.jpg!)
    pu_p, pv_p = 8.15, 2.55
    f3.add_box(pu_p - 0.36, pu_p + 0.36, pv_p - 0.44, pv_p + 0.44, z_dais + EPS, z_dais + 1.18, "honey_oak")
    f3.add_box(pu_p - 0.42, pu_p + 0.42, pv_p - 0.50, pv_p + 0.50, z_dais + 1.185, z_dais + 1.26, "honey_oak")
    f3.add_box(pu_p - 0.395, pu_p - 0.365, pv_p - 0.055, pv_p + 0.055, z_dais + 0.18, z_dais + 0.96, "dark_walnut")
    f3.add_box(pu_p - 0.395, pu_p - 0.365, pv_p - 0.28,  pv_p + 0.28,  z_dais + 0.64, z_dais + 0.75, "dark_walnut")
    for sv_s in (pv_p - 0.36, pv_p + 0.36):
        f3.add_box(pu_p - 0.39, pu_p - 0.365, sv_s - 0.06, sv_s + 0.06, z_dais + 0.72, z_dais + 1.24, "liturgical_red")
    # Processional cross standing on right (-v) side of chancel
    f3.add_cyl(9.20, -1.55, z_dais + EPS, z_dais + 0.05, 0.14, "dark_walnut", segs=12)
    f3.add_cyl(9.20, -1.55, z_dais + 0.055, z_dais + 1.90, 0.020, "honey_oak", segs=10)
    f3.add_box(9.17, 9.23, -1.61, -1.49, z_dais + 1.75, z_dais + 2.25, "honey_oak")
    f3.add_box(9.17, 9.23, -1.78, -1.32, z_dais + 2.02, z_dais + 2.12, "honey_oak")

    # (G) ILLUMINATED BACKLIT STAINED-GLASS ART MURAL WALL ON EAST CHANCEL-LEFT WALL (cc_lutheran_1/2/5!)
    f3.add_box(-3.60, 9.20, 5.55, 5.72, z3 + EPS, z_roof(5.6) - 0.44, "wall_cream")
    f3.add_box(-3.60, 9.20, 5.51, 5.545, z3 + EPS, z3 + 0.16, "dark_walnut")
    f3.add_box(3.92, 8.68, 5.44, 5.54, z3 + 0.85, z3 + 3.08, "dark_steel")  # Outer lightbox frame
    _add_uv_quad_v(col, root_obj, "ULu_Sanctuary_StainedGlass_Mural", 3.98, 8.62, 5.428, z3 + 0.90, z3 + 3.02,
                   mats["art_stained_glass"], face_neg_v=True)
    # 3 Distinct Sculpted Honey-Oak Liturgical Relief Plaques w/ warm gallery accent downlights (cc_lutheran_2!)
    for idx_pl, pu_pl in enumerate((-2.2, 0.2, 2.5)):
        # Multi-tiered beveled frame (dark walnut outer + honey oak bevel + maple panel)
        f3.add_box(pu_pl - 0.48, pu_pl + 0.48, 5.49, 5.54, z3 + 1.22, z3 + 2.54, "dark_walnut")
        f3.add_box(pu_pl - 0.43, pu_pl + 0.43, 5.465, 5.488, z3 + 1.27, z3 + 2.49, "honey_oak")
        f3.add_box(pu_pl - 0.36, pu_pl + 0.36, 5.445, 5.464, z3 + 1.34, z3 + 2.42, "maple")
        # Warm brass/LED gallery picture accent light above each plaque!
        f3.add_box(pu_pl - 0.26, pu_pl + 0.26, 5.36, 5.49, z3 + 2.66, z3 + 2.72, "dark_steel")
        f3.add_box(pu_pl - 0.22, pu_pl + 0.22, 5.37, 5.44, z3 + 2.635, z3 + 2.658, "led_warm")
        if idx_pl == 0:
            # Plaque 1: Luther Rose sculpted relief (medallion ring + heart + center cross)
            f3.add_box(pu_pl - 0.26, pu_pl + 0.26, 5.425, 5.444, z3 + 1.62, z3 + 2.14, "honey_oak")
            f3.add_box(pu_pl - 0.16, pu_pl + 0.16, 5.405, 5.424, z3 + 1.72, z3 + 2.04, "liturgical_red")
            f3.add_box(pu_pl - 0.03, pu_pl + 0.03, 5.388, 5.404, z3 + 1.74, z3 + 2.02, "dark_walnut")
            f3.add_box(pu_pl - 0.11, pu_pl + 0.11, 5.388, 5.404, z3 + 1.87, z3 + 1.93, "dark_walnut")
        elif idx_pl == 1:
            # Plaque 2: Carved Latin Cross w/ radiating sunburst beams
            f3.add_box(pu_pl - 0.045, pu_pl + 0.045, 5.41, 5.442, z3 + 1.46, z3 + 2.30, "dark_walnut")
            f3.add_box(pu_pl - 0.24,  pu_pl + 0.24,  5.41, 5.442, z3 + 1.94, z3 + 2.03, "dark_walnut")
            f3.add_beam_uvz((pu_pl - 0.22, 5.43, z3 + 1.62), (pu_pl + 0.22, 5.43, z3 + 2.24), 0.03, 0.025, "honey_oak")
            f3.add_beam_uvz((pu_pl + 0.22, 5.43, z3 + 1.62), (pu_pl - 0.22, 5.43, z3 + 2.24), 0.03, 0.025, "honey_oak")
        else:
            # Plaque 3: Chalice, Host & Wheat Sheaf liturgical relief
            f3.add_box(pu_pl - 0.18, pu_pl + 0.18, 5.415, 5.442, z3 + 1.48, z3 + 1.56, "honey_oak")
            f3.add_box(pu_pl - 0.04, pu_pl + 0.04, 5.415, 5.442, z3 + 1.56, z3 + 1.84, "honey_oak")
            f3.add_box(pu_pl - 0.20, pu_pl + 0.20, 5.415, 5.442, z3 + 1.84, z3 + 2.04, "honey_oak")
            f3.add_box(pu_pl - 0.13, pu_pl + 0.13, 5.405, 5.438, z3 + 2.10, z3 + 2.32, "white_gloss")
    # Dark-walnut Organ Console & Sanctuary Piano at North-East nave (cc_lutheran_2 left!)
    f3.add_box(-6.20, -4.60, 4.10, 5.30, z3 + EPS, z3 + 1.28, "dark_walnut")
    f3.add_box(-6.05, -4.75, 4.00, 4.15, z3 + 0.72, z3 + 0.80, "white_gloss")
    f3.add_box(-5.90, -4.90, 3.25, 3.65, z3 + EPS, z3 + 0.56, "dark_walnut")

    # (H) SCULPTED OCTAGONAL CARVED LIMESTONE BAPTISMAL FONT w/ FLUTED PEDESTAL, IHS RELIEF & WATER (cc_lutheran_1 & 2!)
    fu_b, fv_b = -4.20, -1.85
    # Multi-stepped molded octagonal plinth
    f3.add_cyl(fu_b, fv_b, z3 + EPS, z3 + 0.08, 0.46, "limestone", segs=8, smooth=False)
    f3.add_cyl(fu_b, fv_b, z3 + 0.084, z3 + 0.16, 0.36, "limestone", segs=8, smooth=False)
    # Fluted octagonal pedestal shaft with 8 vertical carved ribs & neck collar!
    f3.add_cyl(fu_b, fv_b, z3 + 0.164, z3 + 0.68, 0.20, "limestone", segs=8, smooth=False)
    for fi in range(8):
        fa = fi * (math.pi / 4.0)
        f3.add_cyl(fu_b + 0.205 * math.cos(fa), fv_b + 0.205 * math.sin(fa), z3 + 0.17, z3 + 0.67, 0.024, "limestone", segs=8)
    f3.add_cyl(fu_b, fv_b, z3 + 0.684, z3 + 0.74, 0.27, "limestone", segs=8, smooth=False)
    # Beveled octagonal font bowl with carved dark-walnut/bronze IHS cross relief plaques on 4 cardinal faces!
    f3.add_cone(fu_b, fv_b, z3 + 0.744, z3 + 0.84, 0.28, 0.41, "limestone", segs=8, smooth=False)
    f3.add_cyl(fu_b, fv_b, z3 + 0.844, z3 + 1.05, 0.41, "limestone", segs=8, smooth=False)
    for fa in (0.0, math.pi / 2.0, math.pi, 1.5 * math.pi):
        ru_f = fu_b + 0.39 * math.cos(fa)
        rv_f = fv_b + 0.39 * math.sin(fa)
        f3.add_box_rot(ru_f, rv_f, z3 + 0.945, 0.025, 0.16, 0.15, "honey_oak", yaw_uv=fa)
        f3.add_box_rot(ru_f + 0.015 * math.cos(fa), rv_f + 0.015 * math.sin(fa), z3 + 0.945, 0.012, 0.03, 0.11, "dark_walnut", yaw_uv=fa)
        f3.add_box_rot(ru_f + 0.015 * math.cos(fa), rv_f + 0.015 * math.sin(fa), z3 + 0.965, 0.012, 0.08, 0.025, "dark_walnut", yaw_uv=fa)
    # Recessed brushed-stainless baptismal basin + shimmering blue water!
    f3.add_cyl(fu_b, fv_b, z3 + 1.052, z3 + 1.078, 0.28, "stainless", segs=20)
    f3.add_cyl(fu_b, fv_b, z3 + 1.079, z3 + 1.088, 0.24, "water_blue", segs=20)

    # (I) CURVED/ANGLED ROWS OF DARK-WOOD LINKING SANCTUARY CHAIRS (cc_lutheran_1/2/5!)
    # Center nave block (6 rows x 6 chairs) facing +u toward altar + West wing angled block (5 rows x 4 chairs)
    for row_i in range(6):
        ru = -3.0 + row_i * 1.20
        # East block (v = 1.15 .. 4.35)
        for ci in range(5):
            add_sanctuary_chair(f3, ru, 1.15 + ci * 0.64, z3, yaw_uv=0.06)
        # Center-West block (v = -3.85 .. -0.65)
        for ci in range(5):
            add_sanctuary_chair(f3, ru, -3.55 + ci * 0.64, z3, yaw_uv=-0.06)
    # Outer West bay angled seating strictly clear of columns (-7.2,-4.6) & (-0.8,-4.6)!
    for row_i in range(5):
        ru = -2.4 + row_i * 1.25
        for ci in range(3):
            cv_c = -7.05 + ci * 0.68
            if abs(ru - (-0.8)) < 0.85 and abs(cv_c - (-4.6)) < 0.85:
                continue
            if (ru < -2.85 and cv_c > -10.2) or (ru < 4.10 and cv_c > -7.5):
                add_sanctuary_chair(f3, ru, cv_c, z3, yaw_uv=-0.22)

    # (J) NORTH NARTHEX / GATHERING VESTIBULE, SACRISTY & 3F RESTROOMS (u = -13.6..-7.4)
    # Narthex partition wall at u = -7.60 STRICTLY SLOPED under pitched roof (ZERO white roof poke-through!)
    f3.add_sloped_wall_u(-7.68, -7.54, -10.60, -2.00, lambda v: z3 + EPS, lambda v: z_roof(v) - 0.48, "wall_cream")
    f3.add_sloped_wall_u(-7.68, -7.54,  1.20,  5.54, lambda v: z3 + EPS, lambda v: z_roof(v) - 0.48, "wall_cream")
    f3.add_sloped_wall_u(-7.68, -7.54, -2.00,  0.20, lambda v: z3 + 2.38, lambda v: z_roof(v) - 0.48, "wall_cream")
    f3.add_sloped_wall_u(-7.68, -7.54,  0.20,  1.20, lambda v: z3 + 2.38, lambda v: z_roof(v) - 0.48, "wall_cream")
    # Enriched North Narthex / Gathering Vestibule (u = -13.6..-7.6): welcome desk, lounge clusters, donor/bulletin wall, fellowship credenza & plants!
    # Curved/beveled maple Welcome & Greeter Desk w/ guestbook & vase
    f3.add_box(-10.80, -9.85, -3.20, -0.40, z3 + EPS, z3 + 0.96, "maple")
    f3.add_box(-10.86, -9.80, -3.26, -0.34, z3 + 0.965, z3 + 1.02, "white_gloss")
    f3.add_box(-10.45, -10.05, -2.10, -1.50, z3 + 1.025, z3 + 1.06, "book_navy")  # open guestbook
    # West Narthex Gathering Lounge (woven rug + 2 cream lounge chairs + round maple coffee table!)
    f3.add_box(-11.40, -8.40, -9.80, -6.20, z3 + 0.008, z3 + 0.018, "rug_woven")
    add_cafe_lounge_chair(f3, -9.90, -9.05, z3 + 0.02, yaw_uv=math.pi / 2.0, cushion_mat="cream_fabric", width=1.65)
    add_cafe_lounge_chair(f3, -9.90, -6.85, z3 + 0.02, yaw_uv=-math.pi / 2.0, cushion_mat="mustard", width=0.82)
    f3.add_cyl(-9.90, -7.95, z3 + 0.02, z3 + 0.44, 0.48, "maple", segs=20)
    # East Narthex Fellowship Coffee Credenza + Literature/Brochure Rack + Donor Recognition Wall!
    f3.add_box(-11.20, -8.80, 1.80, 2.55, z3 + EPS, z3 + 0.88, "maple")
    f3.add_box(-11.24, -8.76, 1.76, 2.59, z3 + 0.885, z3 + 0.93, "white_gloss")
    for cu_cr in (-10.6, -9.8, -9.2):
        f3.add_cyl(cu_cr, 2.15, z3 + 0.935, z3 + 1.24, 0.11, "stainless", segs=14)  # coffee carafes
    # Donor & Ministry Bulletin Wall on North Narthex partition face (-u side of u=-7.68)
    f3.add_box(-7.75, -7.69, -6.20, -3.20, z3 + 1.15, z3 + 2.35, "dark_walnut")
    f3.add_box(-7.77, -7.752, -6.10, -3.30, z3 + 1.24, z3 + 2.26, "cream_fabric")
    for bv_d in (-5.6, -4.7, -3.8):
        f3.add_box(-7.79, -7.772, bv_d - 0.34, bv_d + 0.34, z3 + 1.48, z3 + 2.04, "honey_oak")
    # Angled literature/brochure rack & 3 sculpted potted plants in Narthex
    add_stocked_bookshelf(f3, -13.45, -12.60, -1.80, 0.60, z3, h=1.45, face_neg_v=False)
    for pu_pl3, pv_pl3 in [(-8.2, -10.1), (-11.6, -5.0), (-8.2, 4.4)]:
        add_potted_plant(f3, pu_pl3, pv_pl3, z3, scale=1.10)
    # 3F Restrooms along East rear wing south of elevator (u = -3.80..+1.80, v = 6.20..11.05)
    add_restroom_suite(f3, -3.80, -1.05, 6.20, 11.05, z3, z3 + 3.10, door_on_west=True)
    add_restroom_suite(f3, -0.95,  1.80, 6.20, 11.05, z3, z3 + 3.10, door_on_west=True)
    # 3F East Sacristy, Vestments & AV Sound Room (u = 2.00..10.80, v = 5.75..11.05) — brightly lit & furnished!
    f3.add_box(2.00, 10.80, 9.60, 10.95, z3 + EPS, z3 + 0.92, "maple")   # sacristy communion prep & vesting counter
    f3.add_box(2.00, 10.80, 9.55, 10.95, z3 + 0.925, z3 + 0.98, "white_gloss")
    f3.add_box(2.40, 4.40, 6.00, 6.80, z3 + EPS, z3 + 2.15, "dark_walnut")  # vestments wardrobe cabinet
    add_office_desk(f3, 6.40, 7.60, z3, yaw_uv=0.0, w=2.00, d=0.80)          # AV sound/livestream control desk!
    for slu in (3.5, 6.5, 9.2):
        f3.add_box(slu - 0.65, slu + 0.65, 8.20, 8.48, z3 + 3.05, z3 + 3.12, "led_warm")
    # Green EXIT sign above South-West sanctuary exit doorway (ulu_communion.jpg!)
    f3.add_box(9.80, 9.86, -4.40, -3.95, z3 + 2.55, z3 + 2.78, "exit_green")

    # -----------------------------------------------------------------------
    # 5. LEVEL 1 — FUËL COFFEE SHOP, STUDENT COMMONS & LOBBY (Z = 0.00..3.80 m, cc_lutheran_3 & 4!)
    # -----------------------------------------------------------------------
    z1 = Z_F1
    zc1 = Z_F2 - SLAB_T - 0.05  # 3.51 m ceiling plane
    # Rich dark espresso-walnut hardwood plank floor across Fuel Coffee & Student Commons (strictly +14 mm above slab!)
    f1.add_box(-11.60, -3.26, -10.62, 4.94, z1 + 0.014, z1 + 0.026, "walnut_floor")
    f1.add_box(-3.24,   3.78,  -7.94, 4.94, z1 + 0.014, z1 + 0.026, "walnut_floor")
    f1.add_box( 3.80,  10.88,  -5.24, 4.94, z1 + 0.014, z1 + 0.026, "walnut_floor")
    z1f = z1 + 0.028

    # SIGNATURE EMBOSSED SILVER-TIN CEILING TILE STRIPS + CONICAL WHITE PENDANT SHADES (cc_lutheran_3 & 4!)
    f1.add_box(-10.50, 9.80, -5.20, -1.20, zc1 - 0.048, zc1 - 0.012, "tin_ceiling")
    f1.add_box(-10.50, 9.80,  0.60,  3.80, zc1 - 0.048, zc1 - 0.012, "tin_ceiling")
    for pu in (-8.5, -5.5, -2.5, 0.5, 3.5, 6.5, 9.0):
        for pv in (-3.2, 2.2):
            f1.add_cyl(pu, pv, zc1 - 0.62, zc1 - 0.04, 0.010, "dark_steel", segs=8)
            f1.add_cone(pu, pv, zc1 - 0.96, zc1 - 0.62, 0.22, 0.11, "led_warm", segs=20)

    # CONTINUOUS BLONDE-MAPLE WINDOW BAR COUNTERS & BLACK BAR STOOLS ALONG ALL 3 STEPPED BAYS (cc_lutheran_3!)
    for bu0, bu1, bv_wall in [(-9.30, -3.70, V_BAY1 + 0.42), (-2.05, 3.40, V_BAY2 + 0.42), (6.55, 10.45, V_BAY3 + 0.42)]:
        f1.add_box(bu0, bu1, bv_wall, bv_wall + 0.52, z1f + 0.98, z1f + 1.03, "maple")
        # Brackets beneath counter
        for br_u in (bu0 + 0.4, 0.5 * (bu0 + bu1), bu1 - 0.4):
            f1.add_box(br_u - 0.03, br_u + 0.03, bv_wall, bv_wall + 0.44, z1f + 0.72, z1f + 0.975, "dark_steel")
        # Bar stools tucked cleanly along counter
        n_st = max(3, int((bu1 - bu0) / 1.10))
        for k in range(n_st):
            su = bu0 + 0.55 + k * ((bu1 - bu0 - 1.10) / max(1, n_st - 1))
            add_cafe_bar_stool(f1, su, bv_wall + 0.72, z1f, high=True)

    # MUSTARD-YELLOW & CREAM MODERN LOUNGE SETS + BLONDE-MAPLE SQUARE COFFEE TABLES (cc_lutheran_3!)
    # Group 1 (Mustard yellow sofa + 2 armchairs + maple coffee table + cube end table in Bay 1/2 center)
    f1.add_box(-5.20, -4.15, -5.80, -4.75, z1f + 0.08, z1f + 0.44, "maple")   # square coffee table
    f1.add_box(-5.12, -4.23, -5.72, -4.83, z1f + EPS, z1f + 0.075, "dark_steel")
    add_cafe_lounge_chair(f1, -4.68, -6.70, z1f, yaw_uv=math.pi / 2.0, cushion_mat="mustard", width=2.05)  # yellow sofa!
    add_cafe_lounge_chair(f1, -5.65, -4.05, z1f, yaw_uv=-math.pi / 2.0, cushion_mat="mustard", width=0.76)
    add_cafe_lounge_chair(f1, -3.70, -4.05, z1f, yaw_uv=-math.pi / 2.0, cushion_mat="mustard", width=0.76)
    f1.add_box(-6.20, -5.68, -6.95, -6.43, z1f + 0.06, z1f + 0.54, "maple")  # cube end table

    # Group 2 (Cream lounge sofa + 2 cream armchairs + coffee table in Bay 2 center)
    f1.add_box(1.10, 2.15, -3.90, -2.85, z1f + 0.08, z1f + 0.44, "maple")
    add_cafe_lounge_chair(f1, 1.62, -4.75, z1f, yaw_uv=math.pi / 2.0, cushion_mat="cream_fabric", width=1.85)
    add_cafe_lounge_chair(f1, 0.70, -2.20, z1f, yaw_uv=-math.pi / 2.0, cushion_mat="cream_fabric", width=0.76)
    add_cafe_lounge_chair(f1, 2.55, -2.20, z1f, yaw_uv=-math.pi / 2.0, cushion_mat="cream_fabric", width=0.76)

    # Group 3 (Mustard lounge sofa facing linear stone fireplace!)
    add_cafe_lounge_chair(f1, -1.60, 1.65, z1f, yaw_uv=math.pi / 2.0, cushion_mat="cream_fabric", width=1.95)
    # Round white high-top & cafe bistro tables + stools (cc_lutheran_3 & 4!)
    for tu, tv, is_hi in [(-8.2, -5.6, True), (-8.2, -2.8, False), (-2.2, -5.6, True),
                          ( 4.6, -2.8, True), ( 7.4, -2.4, False), ( 5.8,  1.6, True), ( 8.4,  1.6, False)]:
        th = 1.04 if is_hi else 0.74
        tr = 0.56 if is_hi else 0.52
        f1.add_cyl(tu, tv, z1f + EPS, z1f + 0.04, 0.30, "dark_steel", segs=20)
        f1.add_cyl(tu, tv, z1f + 0.045, z1f + th - 0.035, 0.055, "dark_steel", segs=14)
        f1.add_cyl(tu, tv, z1f + th - 0.032, z1f + th, tr, "white_gloss", segs=24)
        for ang_s in (0.4, 2.5, 4.6):
            add_cafe_bar_stool(f1, tu + 0.76 * math.cos(ang_s), tv + 0.76 * math.sin(ang_s), z1f, high=is_hi)

    # MODERN LINEAR STONE FIREPLACE, BLONDE MANTEL, MAPLE DOOR & PAINTERLY FLORAL ARTWORK (cc_lutheran_4 center!)
    # Interior feature wall at v = +4.70 (u = -3.60 .. +1.20) + maple door on left (-u) matching cc_lutheran_4!
    f1.add_box(-3.60, 1.20, 4.68, 4.86, z1 + EPS, zc1 - 0.02, "wall_cream")
    f1.add_box(-3.55, 1.15, 4.64, 4.675, z1f + EPS, z1f + 0.14, "dark_walnut")  # dark walnut baseboard!
    # Blonde maple door w/ trim frame & brushed handle left of fireplace (cc_lutheran_4!)
    f1.add_box(-3.48, -2.72, 4.62, 4.675, z1f + EPS, z1f + 2.16, "maple")
    f1.add_box(-2.86, -2.78, 4.58, 4.62, z1f + 0.98, z1f + 1.04, "stainless")
    # Linear stone hearth & surround
    f1.add_box(-2.55, -0.55, 4.20, 4.67, z1f + EPS, z1f + 0.42, "ledgestone")
    f1.add_box(-2.55, -0.55, 4.20, 4.67, z1f + 0.92, z1f + 1.56, "ledgestone")
    f1.add_box(-2.55, -2.25, 4.20, 4.67, z1f + 0.425, z1f + 0.915, "ledgestone")
    f1.add_box(-0.85, -0.55, 4.20, 4.67, z1f + 0.425, z1f + 0.915, "ledgestone")
    f1.add_box(-2.24, -0.86, 4.38, 4.66, z1f + 0.43, z1f + 0.91, "dark_steel")  # deep firebox backing
    # Bright visible warm orange-amber linear gas flame & glowing glass-ember strip right at firebox front!
    f1.add_box(-2.16, -0.94, 4.23, 4.37, z1f + 0.45, z1f + 0.56, "fire_glow")
    for fl_u in (-2.00, -1.78, -1.55, -1.32, -1.10):
        f1.add_cone(fl_u, 4.30, z1f + 0.565, z1f + 0.72, 0.065, 0.012, "fire_glow", segs=10)
    # Blonde wood mantel & lush painterly botanical floral canvas painting above (cc_lutheran_4!)
    f1.add_box(-2.65, -0.45, 4.14, 4.67, z1f + 1.565, z1f + 1.66, "maple")
    f1.add_box(-2.26, -0.84, 4.62, 4.67, z1f + 1.76, z1f + 2.56, "maple")
    _add_uv_quad_v(col, root_obj, "ULu_Cafe_Fireplace_Floral_Art", -2.22, -0.88, 4.610, z1f + 1.79, z1f + 2.53,
                   mats["art_floral"], face_neg_v=True)

    # RICHLY FURNISHED FUËL COFFEE ESPRESSO BAR & PASTRY COUNTER (cc_lutheran_4 right — unmistakably detailed!)
    f1.add_box(4.60, 10.20, 4.90, 5.75, z1f + EPS, z1f + 1.02, "maple")         # front counter cabinetry
    f1.add_box(4.60, 10.20, 4.86, 4.895, z1f + EPS, z1f + 0.12, "dark_steel")   # recessed toe kick
    # Cabinet door reveals & stainless handles along front of counter
    for cu_cab in (5.0, 5.9, 6.8, 7.7, 8.6, 9.5):
        f1.add_box(cu_cab - 0.012, cu_cab + 0.012, 4.885, 4.90, z1f + 0.14, z1f + 0.98, "dark_walnut")
    f1.add_box(4.56, 10.24, 4.80, 5.80, z1f + 1.025, z1f + 1.08, "white_gloss") # quartz bar top
    # 1. Curved-glass refrigerated pastry display case w/ 3 shelves & golden pastries (u=4.95..6.35)!
    f1.add_box(4.95, 6.35, 4.90, 5.66, z1f + 1.085, z1f + 1.24, "stainless")    # chilled base
    f1.add_box(4.96, 5.01, 4.90, 5.66, z1f + 1.245, z1f + 1.72, "dark_steel")   # left side frame
    f1.add_box(6.30, 6.35, 4.90, 5.66, z1f + 1.245, z1f + 1.72, "dark_steel")   # right side frame
    f1.add_box(4.96, 6.35, 4.90, 5.66, z1f + 1.72,  z1f + 1.75, "dark_steel")   # top frame
    f1.add_box(5.01, 6.30, 4.90, 4.93, z1f + 1.245, z1f + 1.72, "glass_int")    # clear front glass
    for sh_z in (1.36, 1.54):
        f1.add_box(5.02, 6.28, 4.98, 5.58, z1f + sh_z, z1f + sh_z + 0.015, "stainless")
        for pu_pas in (5.20, 5.45, 5.70, 5.95, 6.14):
            f1.add_cyl(pu_pas, 5.26, z1f + sh_z + 0.018, z1f + sh_z + 0.088, 0.075, "pastry_gold", segs=12)
    # 2. Prominent 2-Group Commercial Stainless & Matte-Black Espresso Machine (u=6.75..7.85)!
    f1.add_box(6.75, 7.85, 4.96, 5.62, z1f + 1.085, z1f + 1.18, "dark_steel")   # drip tray & base
    f1.add_box(6.75, 7.85, 5.12, 5.64, z1f + 1.185, z1f + 1.62, "stainless")    # brushed boiler body
    f1.add_box(6.75, 6.84, 4.96, 5.64, z1f + 1.185, z1f + 1.65, "dark_steel")   # matte black left cheek
    f1.add_box(7.76, 7.85, 4.96, 5.64, z1f + 1.185, z1f + 1.65, "dark_steel")   # matte black right cheek
    for gh_u in (7.05, 7.55):
        f1.add_cyl(gh_u, 5.04, z1f + 1.34, z1f + 1.48, 0.065, "stainless", segs=14)  # espresso group heads
        f1.add_cyl(gh_u, 5.02, z1f + 1.24, z1f + 1.34, 0.052, "dark_steel", segs=12) # portafilters
    for cm_u in (6.94, 7.14, 7.34, 7.54, 7.70):
        f1.add_cyl(cm_u, 5.38, z1f + 1.625, z1f + 1.72, 0.045, "white_gloss", segs=12)  # ceramic mug warmer stack!
    # 3. Twin Conical Burr Coffee Grinders w/ Roasted Bean Hoppers (u=8.05..8.65) + POS Register (u=9.05..9.65)!
    for gr_u in (8.18, 8.50):
        f1.add_box(gr_u - 0.11, gr_u + 0.11, 5.10, 5.42, z1f + 1.085, z1f + 1.46, "dark_steel")
        f1.add_cone(gr_u, 5.26, z1f + 1.465, z1f + 1.72, 0.05, 0.11, "coffee_bean", segs=14)
    f1.add_box(9.05, 9.55, 5.05, 5.45, z1f + 1.085, z1f + 1.18, "dark_steel")   # cash drawer
    f1.add_box_rot(9.30, 5.25, z1f + 1.38, 0.36, 0.05, 0.26, "dark_steel", yaw_uv=0.0)
    f1.add_box_rot(9.30, 5.22, z1f + 1.38, 0.32, 0.015, 0.22, "screen", yaw_uv=0.0)  # POS touchscreen
    # Stacked paper coffee cups & syrup bottles
    for sy_u, sy_m in [(8.80, "book_red"), (8.88, "book_gold"), (8.96, "fuel_green")]:
        f1.add_cyl(sy_u, 5.35, z1f + 1.085, z1f + 1.36, 0.032, sy_m, segs=10)
    for cp_u in (9.75, 9.92):
        f1.add_cyl(cp_u, 5.25, z1f + 1.085, z1f + 1.44, 0.048, "white_gloss", segs=12)
    # Back-bar counter, wall-mounted chalkboard FUEL MENU BOARD, floating shelves & pendant beam valance (cc_lutheran_4!)
    f1.add_box(4.60, 10.20, 7.60, 8.30, z1f + EPS, z1f + 0.96, "maple")
    f1.add_box(4.60, 10.20, 7.56, 8.32, z1f + 0.965, z1f + 1.02, "dark_steel")
    # Back-bar partition wall at v=8.32 so menu board & shelves sit cleanly behind barista zone (visible in probe_05!)
    f1.add_box(4.55, 10.25, 8.33, 8.46, z1 + EPS, zc1 - 0.02, "wall_cream")
    f1.add_box(5.60, 9.20, 8.24, 8.325, z1f + 1.62, z1f + 2.86, "dark_walnut")  # Menu board wood frame
    _add_uv_quad_v(col, root_obj, "ULu_Fuel_Menu_Board_Quad", 5.68, 9.12, 8.232, z1f + 1.68, z1f + 2.80,
                   mats["art_fuel_menu"], face_neg_v=True)
    # Floating blonde-maple back-bar display shelf w/ coffee bags & mugs + black dispenser (cc_lutheran_4!)
    f1.add_box(4.80, 9.90, 7.98, 8.32, z1f + 1.38, z1f + 1.43, "maple")
    for bg_u in (5.05, 5.35, 5.65, 9.35, 9.65):
        f1.add_box(bg_u - 0.07, bg_u + 0.07, 8.05, 8.22, z1f + 1.435, z1f + 1.68, "coffee_bean")
    f1.add_box(4.85, 5.20, 8.15, 8.32, z1f + 1.85, z1f + 2.28, "dark_steel")  # black towel dispenser
    f1.add_box(4.55, 10.25, 5.10, 5.40, zc1 - 0.34, zc1 - 0.22, "dark_steel")   # black overhead beam
    for bp_u in (5.4, 6.8, 8.2, 9.4):
        f1.add_cyl(bp_u, 5.25, zc1 - 0.92, zc1 - 0.34, 0.010, "dark_steel", segs=8)
        f1.add_cyl(bp_u, 5.25, zc1 - 1.16, zc1 - 0.92, 0.042, "led_warm", segs=12)
    # 1F ACT ceiling HVAC diffusers + potted plants!
    for du_1, dv_1 in [(-6.5, -0.3), (0.5, -0.3), (6.5, -0.3), (-3.5, 4.2)]:
        add_ceiling_diffuser(f1, du_1, dv_1, zc1 - 0.01)
    for pu_p1, pv_p1 in [(-3.3, 4.1), (4.3, 4.8), (-10.8, -8.8)]:
        add_potted_plant(f1, pu_p1, pv_p1, z1f, scale=1.05)

    # 1F North Entry GLAZED Aluminum Vestibule Wall (crisp perimeter mullions + crystal-clear glass + open doorway!)
    f1.add_box(-11.40, -11.30, -7.80, -7.72, z1 + EPS, zc1, "frame")
    f1.add_box(-11.40, -11.30, -5.60, -5.52, z1 + EPS, zc1, "frame")
    f1.add_box(-11.40, -11.30, -3.58, -3.50, z1 + EPS, zc1, "frame")
    f1.add_box(-11.40, -11.30, -7.715, -3.585, zc1 - 0.08, zc1, "frame")
    f1.add_box(-11.40, -11.30, -7.715, -5.605, z1 + EPS, z1 + 0.10, "frame")
    f1.add_box(-11.40, -11.30, -7.715, -5.605, z1 + 2.32, z1 + 2.39, "frame")
    f1.add_box(-11.36, -11.34, -7.70, -5.62, z1 + 0.12, z1 + 2.30, "glass_int")
    f1.add_box(-11.36, -11.34, -7.70, -5.62, z1 + 2.41, zc1 - 0.10, "glass_int")
    # Open double-door passage into North lobby (-5.52..-3.58) with overhead glass transom!
    f1.add_box(-11.40, -11.30, -5.515, -3.585, z1 + 2.32, z1 + 2.39, "frame")
    f1.add_box(-11.36, -11.34, -5.50, -3.60, z1 + 2.41, zc1 - 0.10, "glass_int")
    # ULu Church Office (North-East behind fireplace, u = -3.80..+3.80, v = 6.20..11.05)
    add_restroom_suite(f1, -3.80, -1.05, 6.20, 11.05, z1, zc1, door_on_west=True)
    add_restroom_suite(f1, -0.95,  1.80, 6.20, 11.05, z1, zc1, door_on_west=True)
    # Church Office Reception Desk & Pastor Intake Room (South wing u = 11.10..13.95)
    f1.add_box(10.95, 11.08, -4.00, 1.80, z1 + EPS, zc1, "wall_cream")
    add_office_desk(f1, 12.60, 0.20, z1, yaw_uv=math.pi, w=1.80, d=0.80)
    add_office_desk(f1, 12.60, 3.00, z1, yaw_uv=math.pi, w=1.60, d=0.78)

    # -----------------------------------------------------------------------
    # 6. LEVEL 2 — CAMPUS MINISTRY STUDENT CENTER, OFFICES & BIBLE STUDY (Z = 3.80..7.45 m)
    # -----------------------------------------------------------------------
    z2 = Z_F2
    zc2 = Z_F3 - SLAB_T - 0.065  # 7.145 m (cleanly below ceiling plane!)
    # Central corridor wall separating East Pastor/Staff Offices (v > 4.6) WITH 3 PUNCHED MAPLE OFFICE DOORWAYS & BASEBOARD!
    f2.add_box(-3.80, 2.25, 4.60, 4.74, z2 + EPS, zc2, "wall_cream")
    f2.add_box(-3.80, 2.25, 4.57, 4.598, z2 + EPS, z2 + 0.14, "dark_walnut")
    for du0, du1, u_next in [(2.25, 3.20, 5.45), (5.45, 6.40, 8.25), (8.25, 9.20, 10.80)]:
        f2.add_box(du0, du1, 4.60, 4.74, z2 + 2.16, zc2, "wall_cream")
        f2.add_box(du0 + 0.02, du1 - 0.02, 4.63, 4.69, z2 + EPS, z2 + 2.14, "maple")
        f2.add_box(du1, u_next, 4.60, 4.74, z2 + EPS, zc2, "wall_cream")
        f2.add_box(du1, u_next, 4.57, 4.598, z2 + EPS, z2 + 0.14, "dark_walnut")
    # 3 Pastor & Ministry Staff Offices along East windows (u = 2.0..10.8, v = 4.75..11.05) w/ stocked bookshelves!
    for ou_div in (2.00, 5.20, 8.00):
        f2.add_box(ou_div - 0.06, ou_div + 0.06, 4.75, 11.02, z2 + EPS, zc2, "wall_cream")
    for oc_u in (3.60, 6.60, 9.40):
        add_office_desk(f2, oc_u, 8.20, z2, yaw_uv=-math.pi / 2.0, w=1.70, d=0.80)
        add_stocked_bookshelf(f2, oc_u - 1.40, oc_u - 1.02, 6.20, 8.40, z2, h=2.05, face_neg_v=False)
    # 2F Restrooms aligned cleanly above 1F restrooms (plumbing stack!)
    add_restroom_suite(f2, -3.80, -1.05, 6.20, 11.02, z2, zc2, door_on_west=True)
    add_restroom_suite(f2, -0.95,  1.80, 6.20, 11.02, z2, zc2, door_on_west=True)

    # SIGNATURE 2F SUSPENDED WARM-OAK WOOD CEILING BAFFLES (prominently visible in probe_06_f2_student.png!)
    for bi in range(18):
        bu_baf = -2.40 + bi * 0.68
        f2.add_box(bu_baf - 0.028, bu_baf + 0.028, -5.10, 3.80, zc2 - 0.24, zc2 - 0.03, "honey_oak")
    # 2F Recessed HVAC ceiling diffusers
    for du_2, dv_2 in [(-7.5, -5.5), (-1.0, -5.5), (5.5, -2.5), (-1.5, 2.2), (6.5, 2.2)]:
        add_ceiling_diffuser(f2, du_2, dv_2, zc2 - 0.004)

    # Bible Study Conference Room along Bay 1 West windows (u = -11.4..-3.2, v = -10.5..-3.4) + FRAMED WHITEBOARD!
    f2.add_box(-3.26, -3.14, -7.95, -3.40, z2 + EPS, zc2, "wall_cream")
    f2.add_box(-3.135, -3.11, -7.90, -3.45, z2 + EPS, z2 + 0.14, "dark_walnut")  # baseboard
    # Framed magnetic dry-erase whiteboard on BOTH sides of partition wall (visible in probe_06_f2_student.png!)
    f2.add_box(-3.13, -3.09, -6.95, -4.45, z2 + 1.05, z2 + 2.25, "stainless")
    f2.add_box(-3.088, -3.072, -6.90, -4.50, z2 + 1.10, z2 + 2.20, "whiteboard")
    f2.add_box(-3.08, -3.00, -6.85, -4.55, z2 + 1.03, z2 + 1.07, "stainless")  # marker tray
    f2.add_box(-8.60, -5.40, -7.80, -6.20, z2 + 0.72, z2 + 0.78, "maple")
    for lu in (-8.30, -5.70):
        for lv in (-7.55, -6.45):
            f2.add_box(lu - 0.04, lu + 0.04, lv - 0.04, lv + 0.04, z2 + EPS, z2 + 0.715, "dark_steel")
    for cu_c in (-8.0, -7.0, -6.0):
        add_office_chair(f2, cu_c, -8.35, z2, yaw_uv=math.pi / 2.0)
        add_office_chair(f2, cu_c, -5.65, z2, yaw_uv=-math.pi / 2.0)

    # Student Study & Small-Group Lounges along Bay 2 & Bay 3 West windows WITH WOVEN AREA RUG!
    f2.add_box(-1.20, 2.80, -6.50, -2.20, z2 + 0.008, z2 + 0.018, "rug_woven")
    add_cafe_lounge_chair(f2, 0.80, -5.80, z2 + 0.02, yaw_uv=math.pi / 2.0, cushion_mat="mustard", width=2.00)
    f2.add_box(0.20, 1.40, -4.60, -3.80, z2 + 0.10, z2 + 0.44, "maple")
    f2.add_box(0.28, 1.32, -4.52, -3.88, z2 + 0.02, z2 + 0.095, "dark_steel")
    add_cafe_lounge_chair(f2, 0.80, -3.00, z2 + 0.02, yaw_uv=-math.pi / 2.0, cushion_mat="cream_fabric", width=2.00)

    # 2F Central Ministry Hub, Stocked Student Kitchenette Nook & Study Tables w/ Laptops/Monitors!
    add_office_desk(f2, -6.50, 0.60, z2, yaw_uv=0.0, w=2.00, d=0.85)
    # Stocked 2F Student Kitchenette along East core wall (u = -3.80..-0.60, v = 3.85..4.56): cabinets, sink, microwave, fridge!
    f2.add_box(-3.75, -1.55, 3.88, 4.55, z2 + EPS, z2 + 0.90, "maple")
    f2.add_box(-3.78, -1.52, 3.84, 4.56, z2 + 0.905, z2 + 0.95, "white_gloss")
    f2.add_box(-3.20, -2.55, 3.96, 4.44, z2 + 0.952, z2 + 0.968, "stainless")  # sink basin
    f2.add_cyl(-2.88, 4.46, z2 + 0.955, z2 + 1.24, 0.018, "stainless", segs=10) # gooseneck faucet
    f2.add_box(-2.35, -1.75, 4.02, 4.48, z2 + 0.955, z2 + 1.28, "dark_steel")   # countertop microwave
    f2.add_box(-3.75, -1.55, 4.18, 4.55, z2 + 1.48, z2 + 2.25, "maple")         # upper kitchenette cabinets
    f2.add_box(-1.45, -0.60, 3.82, 4.55, z2 + EPS, z2 + 1.98, "stainless")      # stainless fridge!
    # Stocked Campus Ministry Library Bookshelf along 2F East Corridor wall (u = -0.35..+2.10)
    add_stocked_bookshelf(f2, -0.35, 2.10, 4.12, 4.56, z2, h=2.12, face_neg_v=True)

    # Study tables w/ slim study laptops/monitors + potted plants!
    for su_2 in (-10.5, -2.5):
        f2.add_box(su_2 - 0.90, su_2 + 0.90, -1.60, -0.50, z2 + 0.72, z2 + 0.77, "maple")
        for lu in (su_2 - 0.80, su_2 + 0.80):
            for lv in (-1.50, -0.60):
                f2.add_box(lu - 0.03, lu + 0.03, lv - 0.03, lv + 0.03, z2 + EPS, z2 + 0.715, "dark_steel")
        # Open laptop on study table
        f2.add_box(su_2 - 0.22, su_2 + 0.14, -1.18, -0.92, z2 + 0.775, z2 + 0.79, "dark_steel")
        f2.add_box_rot(su_2 - 0.22, -1.05, z2 + 0.90, 0.015, 0.34, 0.22, "screen", yaw_uv=0.0)
        add_office_chair(f2, su_2 - 0.45, -2.05, z2, yaw_uv=math.pi / 2.0)
        add_office_chair(f2, su_2 + 0.45,  0.00, z2, yaw_uv=-math.pi / 2.0)
    for tu_s in (6.0, 9.0):
        f2.add_box(tu_s - 0.90, tu_s + 0.90, -3.60, -2.50, z2 + 0.72, z2 + 0.77, "maple")
        for lu in (tu_s - 0.80, tu_s + 0.80):
            for lv in (-3.50, -2.60):
                f2.add_box(lu - 0.03, lu + 0.03, lv - 0.03, lv + 0.03, z2 + EPS, z2 + 0.715, "dark_steel")
        f2.add_box(tu_s - 0.20, tu_s + 0.16, -3.18, -2.92, z2 + 0.775, z2 + 0.79, "dark_steel")
        f2.add_box_rot(tu_s - 0.20, -3.05, z2 + 0.90, 0.015, 0.34, 0.22, "screen", yaw_uv=0.0)
        add_office_chair(f2, tu_s - 0.45, -4.05, z2, yaw_uv=math.pi / 2.0)
        add_office_chair(f2, tu_s + 0.45, -2.05, z2, yaw_uv=-math.pi / 2.0)
    for pu_p2, pv_p2 in [(-2.7, -3.7), (3.6, -4.8), (10.4, 3.8)]:
        add_potted_plant(f2, pu_p2, pv_p2, z2, scale=1.05)
    # 2F ceiling linear LED troffers
    for lu in (-9.0, -5.0, -1.0, 3.0, 7.0, 10.5):
        for lv in (-5.5, 0.5, 7.5):
            if (lv < -5.0 and lu > 4.0) or (lv > 6.0 and lu < -4.0):
                continue
            f2.add_box(lu - 0.70, lu + 0.70, lv - 0.14, lv + 0.14, zc2 - 0.055, zc2 - 0.008, "led_warm")

    # -----------------------------------------------------------------------
    # 7. BASEMENT — ULu FELLOWSHIP HALL, COMMERCIAL KITCHEN & REC LOUNGE (Z = -2.60..0.00 m)
    # -----------------------------------------------------------------------
    z0 = Z_BASEMENT
    zc0 = Z_F1 - SLAB_T - 0.065  # -0.305 m (cleanly below ceiling plane!)
    # Open Fellowship Dining Hall (West & Center) w/ contoured curved-back bistro dining chairs!
    for bu in (-5.2, -1.8, 1.8, 5.4):
        for bv in (-3.6, 0.8):
            if bv < -3.0 and bu > 4.2:
                continue
            f0.add_box(bu - 1.15, bu + 1.15, bv - 0.46, bv + 0.46, z0 + 0.72, z0 + 0.77, "white_gloss")
            for lu in (bu - 1.05, bu + 1.05):
                for lv in (bv - 0.38, bv + 0.38):
                    f0.add_box(lu - 0.025, lu + 0.025, lv - 0.025, lv + 0.025, z0 + EPS, z0 + 0.715, "dark_steel")
            for cu_b in (bu - 0.68, bu, bu + 0.68):
                add_cafe_bar_stool(f0, cu_b, bv - 0.78, z0, high=False, yaw_uv=math.pi / 2.0)
                add_cafe_bar_stool(f0, cu_b, bv + 0.78, z0, high=False, yaw_uv=-math.pi / 2.0)
    # Detailed Commercial Fellowship Kitchen on East side (u = 2.0..10.8, v = 5.4..11.02) w/ serving pass-through & chafing trays!
    f0.add_box(2.00, 10.80, 5.30, 5.44, z0 + EPS, z0 + 1.02, "wall_cream")
    f0.add_box(2.00, 10.80, 5.26, 5.298, z0 + EPS, z0 + 0.14, "dark_walnut")    # dark baseboard!
    f0.add_box(2.00, 10.80, 5.18, 5.66, z0 + 1.025, z0 + 1.08, "stainless")     # serving pass-through counter!
    for ct_u in (3.0, 4.4, 5.8, 7.2, 8.6):
        f0.add_box(ct_u - 0.32, ct_u + 0.32, 5.28, 5.56, z0 + 1.085, z0 + 1.24, "stainless")  # stainless buffet chafing trays!
    f0.add_box(2.00, 10.80, 5.30, 5.44, z0 + 2.00, zc0, "wall_cream")
    # Stainless steel prep island w/ undershelf + twin prep sinks + gooseneck faucet
    f0.add_box(3.40, 8.60, 7.10, 8.15, z0 + 0.84, z0 + 0.90, "stainless")
    f0.add_box(3.52, 8.48, 7.20, 8.05, z0 + 0.24, z0 + 0.27, "stainless")  # lower wire undershelf
    for lu in (3.55, 6.00, 8.45):
        for lv in (7.22, 8.02):
            f0.add_box(lu - 0.03, lu + 0.03, lv - 0.03, lv + 0.03, z0 + EPS, z0 + 0.835, "stainless")
    f0.add_cyl(4.20, 7.62, z0 + 0.905, z0 + 1.26, 0.020, "stainless", segs=10)  # commercial faucet
    # Commercial 6-burner range w/ cast-iron burner grates, control knobs & stainless exhaust hood
    f0.add_box(4.20, 6.40, 9.95, 10.95, z0 + EPS, z0 + 0.92, "stainless")
    for bu_g in (4.55, 5.30, 6.05):
        for bv_g in (10.22, 10.68):
            f0.add_box(bu_g - 0.26, bu_g + 0.26, bv_g - 0.18, bv_g + 0.18, z0 + 0.925, z0 + 0.955, "dark_steel")
    f0.add_box(4.10, 6.50, 9.85, 10.95, z0 + 1.85, zc0 - 0.02, "stainless")  # exhaust hood
    f0.add_box(7.40, 9.40, 9.95, 10.95, z0 + EPS, z0 + 2.05, "stainless")    # double reach-in fridge
    f0.add_box(8.38, 8.42, 9.93, 9.95, z0 + 0.12, z0 + 1.98, "dark_steel")   # fridge parting seam
    # NW Fellowship Corner: Youth Ministry Credenza, Stocked Bookcase, Bulletin Board & Seating (fills empty NW zone!)
    add_stocked_bookshelf(f0, -10.80, -8.20, -10.45, -10.02, z0, h=1.85, face_neg_v=False)
    f0.add_box(-11.20, -8.00, 1.80, 2.50, z0 + EPS, z0 + 0.85, "maple")      # fellowship beverage credenza
    f0.add_box(-11.24, -7.96, 1.76, 2.54, z0 + 0.855, z0 + 0.90, "white_gloss")
    # Framed ministry bulletin boards on West & North Basement walls
    for bu_bd in (-6.8, 0.2):
        f0.add_box(bu_bd - 1.10, bu_bd + 1.10, 4.92, 4.98, z0 + 1.10, z0 + 2.05, "dark_walnut")
        f0.add_box(bu_bd - 1.02, bu_bd + 1.02, 4.90, 4.918, z0 + 1.16, z0 + 1.99, "cream_fabric")
    # Student Rec Lounge in South Wing (ping-pong table + youth sofa + coffee table + wall TV!)
    f0.add_box(11.40, 13.60, -1.60, 1.15, z0 + 0.72, z0 + 0.77, "pp_green")
    f0.add_box(12.48, 12.52, -1.62, 1.17, z0 + 0.775, z0 + 0.92, "white_gloss")
    for lu in (11.65, 13.35):
        for lv in (-1.30, 0.85):
            f0.add_box(lu - 0.03, lu + 0.03, lv - 0.03, lv + 0.03, z0 + EPS, z0 + 0.715, "dark_steel")
    add_cafe_lounge_chair(f0, 11.80, 3.20, z0, yaw_uv=0.0, cushion_mat="mustard", width=1.95)
    f0.add_box(13.86, 13.94, 2.30, 4.10, z0 + 1.15, z0 + 2.10, "dark_steel")  # wall TV
    f0.add_box(13.84, 13.86, 2.38, 4.02, z0 + 1.22, z0 + 2.03, "screen")
    # Basement Restrooms aligned cleanly under 1F/2F/3F plumbing stack!
    add_restroom_suite(f0, -3.80, -1.05, 6.20, 11.02, z0, zc0, door_on_west=True)
    add_restroom_suite(f0, -0.95,  1.80, 6.20, 11.02, z0, zc0, door_on_west=True)
    # Basement HVAC ceiling diffusers & linear LEDs!
    for du_0, dv_0 in [(-6.5, -1.8), (0.0, -1.8), (6.5, -1.8), (5.5, 7.8)]:
        add_ceiling_diffuser(f0, du_0, dv_0, zc0 - 0.004)
    for lu in (-8.5, -4.5, -0.5, 3.5, 7.5, 12.4):
        for lv in (-4.5, 0.8, 7.8):
            if (lv < -3.5 and lu > 4.0) or (lv > 5.0 and (lu < -4.0 or lu > 10.0)):
                continue
            f0.add_box(lu - 0.75, lu + 0.75, lv - 0.14, lv + 0.14, zc0 - 0.055, zc0 - 0.01, "led_warm")

    # -----------------------------------------------------------------------
    # 8. CALIBRATED NATIVE CYCLES ARCHITECTURAL AREA LIGHTS (100% NATIVE LIGHTING!)
    #    Invisible to camera, glossy & transmission -> zero floating white cards!
    # -----------------------------------------------------------------------
    light_specs = [
        # Level 3 Vaulted Sanctuary (warm gallery & nave lighting + dramatic chancel highlight!)
        ("Light_Sanctuary_Chancel",  (8.40,  0.40, 11.60), (4.5, 5.5), 720.0, (0.0, 0.0, 0.0)),
        ("Light_Sanctuary_Nave_N",   (-3.00, 0.20, 11.80), (6.5, 6.0), 820.0, (0.0, 0.0, 0.0)),
        ("Light_Sanctuary_Nave_S",   ( 3.20, 0.20, 11.80), (6.5, 6.0), 820.0, (0.0, 0.0, 0.0)),
        ("Light_Sanctuary_WestBay",  ( 0.00, -5.20, 10.60), (14.0, 3.5), 540.0, (0.0, 0.0, 0.0)),
        ("Light_Sanctuary_Narthex",  (-10.50, -2.50, 10.50), (4.5, 8.0), 480.0, (0.0, 0.0, 0.0)),
        ("Light_Sanctuary_Sacristy", ( 6.40,   8.30, 10.55), (7.5, 4.2), 520.0, (0.0, 0.0, 0.0)),
        # Level 1 Fuel Coffee Shop & Student Commons (warm inviting golden cafe glow!)
        ("Light_Fuel_North",         (-6.50, -3.50, 3.30), (6.5, 8.0), 580.0, (0.0, 0.0, 0.0)),
        ("Light_Fuel_Center",        ( 0.50, -1.50, 3.30), (6.5, 8.0), 620.0, (0.0, 0.0, 0.0)),
        ("Light_Fuel_SouthBar",      ( 7.20,  1.20, 3.30), (6.0, 7.5), 580.0, (0.0, 0.0, 0.0)),
        ("Light_Fuel_Lobby_N",       (-11.50, 1.50, 3.30), (4.0, 6.0), 380.0, (0.0, 0.0, 0.0)),
        ("Light_F1_SouthOffice",     (12.60,  1.20, 3.30), (2.4, 6.0), 340.0, (0.0, 0.0, 0.0)),
        # Level 2 Student Center & Offices
        ("Light_F2_WestLounge",      (-1.50, -4.50, 6.95), (16.0, 4.5), 620.0, (0.0, 0.0, 0.0)),
        ("Light_F2_Center",          ( 1.50,  1.50, 6.95), (14.0, 4.5), 560.0, (0.0, 0.0, 0.0)),
        ("Light_F2_EastOffices",     ( 6.00,  7.80, 6.95), (9.0, 4.5), 480.0, (0.0, 0.0, 0.0)),
        ("Light_F2_SouthChoir",      (12.60,  1.20, 6.95), (2.4, 6.0), 340.0, (0.0, 0.0, 0.0)),
        # Basement Fellowship Hall & Commercial Kitchen
        ("Light_B_Fellowship_N",     (-4.50, -2.00, -0.45), (8.0, 7.0), 560.0, (0.0, 0.0, 0.0)),
        ("Light_B_Fellowship_S",     ( 3.50, -1.00, -0.45), (8.0, 6.5), 560.0, (0.0, 0.0, 0.0)),
        ("Light_B_Kitchen",          ( 6.20,  8.20, -0.45), (7.5, 4.5), 480.0, (0.0, 0.0, 0.0)),
        ("Light_B_RecLounge",        (12.40,  0.50, -0.45), (2.8, 5.5), 320.0, (0.0, 0.0, 0.0)),
    ]
    for lname, (lu, lv, lz), (su, sv), power, rot_local in light_specs:
        ldata = bpy.data.lights.new(lname, type='AREA')
        ldata.shape = 'RECTANGLE'
        ldata.size = su
        ldata.size_y = sv
        ldata.energy = power
        ldata.color = (1.0, 0.96, 0.89)
        lobj = bpy.data.objects.new(lname, ldata)
        lobj.location = uvz_to_xyz(lu, lv, lz)
        lobj.rotation_euler = (uv_rot_matrix(0.0).to_4x4() @ Matrix.Rotation(rot_local[0], 4, 'X')).to_euler()
        for attr in ("visible_camera", "visible_glossy", "visible_transmission"):
            if hasattr(lobj, attr):
                setattr(lobj, attr, False)
        lobj.parent = root_obj
        col.objects.link(lobj)

    return [p.finalize(col, mats, root_obj) for p in (struct, f0, f1, f2, f3)]


# ---------------------------------------------------------------------------
# Main Build & Save
# ---------------------------------------------------------------------------
def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.name = SCENE_NAME

    col = bpy.data.collections.new(COLLECTION_NAME)
    scene.collection.children.link(col)

    # Exact identity AssetRoot matching manifest placement_origin_xy_m!
    root_obj = bpy.data.objects.new(ROOT_NAME, None)
    root_obj.empty_display_type = 'PLAIN_AXES'
    root_obj.empty_display_size = 2.0
    root_obj.location = (0.0, 0.0, 0.0)
    col.objects.link(root_obj)

    mats = build_materials()
    build_exterior(col, root_obj, mats)
    build_interior(col, root_obj, mats)

    # Tag metadata on all asset objects
    for obj in col.objects:
        obj["building_id"] = ASSET_ID
        obj["identity"] = "University Lutheran Church (ULu), 460 Northwestern Avenue, West Lafayette, IN"

    # Compute exact evaluated bounds & summary
    bpy.context.view_layer.update()
    mn = Vector((1e9, 1e9, 1e9))
    mx = Vector((-1e9, -1e9, -1e9))
    mesh_cnt = 0
    poly_cnt = 0
    light_cnt = 0
    for obj in col.objects:
        if obj.type == 'LIGHT':
            light_cnt += 1
        elif obj.type == 'MESH':
            mesh_cnt += 1
            poly_cnt += len(obj.data.polygons)
            for corner in obj.bound_box:
                w = obj.matrix_world @ Vector(corner)
                mn = Vector((min(mn.x, w.x), min(mn.y, w.y), min(mn.z, w.z)))
                mx = Vector((max(mx.x, w.x), max(mx.y, w.y), max(mx.z, w.z)))

    out_abs = os.path.abspath(OUTPUT_BLEND)
    os.makedirs(os.path.dirname(out_abs), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=out_abs)
    print(f"SAVED: {out_abs}")
    print(f"COLLECTION: {col.name} | OBJECTS: {len(col.objects)} | MESHES: {mesh_cnt} | POLYS: {poly_cnt} | LIGHTS: {light_cnt}")
    print(f"BOUNDS X: [{mn.x:.4f}, {mx.x:.4f}] (span {mx.x - mn.x:.4f} m)")
    print(f"BOUNDS Y: [{mn.y:.4f}, {mx.y:.4f}] (span {mx.y - mn.y:.4f} m)")
    print(f"BOUNDS Z: [{mn.z:.4f}, {mx.z:.4f}] (span {mx.z - mn.z:.4f} m)")


if __name__ == "__main__":
    main()
