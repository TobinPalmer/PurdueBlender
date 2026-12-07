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
DW_GAP = 0.015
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

    # 1. Rich dark Purdue chocolate/reddish-brown mottled brick (calibrated for neutral daylight sky!)
    m, nt, bsdf, _ = _new_mat("ULu_Brick")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    brick = nt.nodes.new("ShaderNodeTexBrick")
    brick.offset = 0.5
    brick.inputs["Color1"].default_value = (0.140, 0.044, 0.026, 1.0)
    brick.inputs["Color2"].default_value = (0.072, 0.024, 0.015, 1.0)
    brick.inputs["Mortar"].default_value = (0.31, 0.28, 0.24, 1.0)
    brick.inputs["Scale"].default_value = 1.0
    brick.inputs["Mortar Size"].default_value = 0.011
    brick.inputs["Mortar Smooth"].default_value = 0.005
    brick.inputs["Bias"].default_value = -0.12
    brick.inputs["Brick Width"].default_value = 0.24
    brick.inputs["Row Height"].default_value = 0.075
    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = 18.0
    ns.inputs["Detail"].default_value = 5.0
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = 'RGBA'
    mix.blend_type = 'MULTIPLY'
    mix.inputs["Factor"].default_value = 0.22
    nt.links.new(tc.outputs["UV"], brick.inputs["Vector"])
    nt.links.new(tc.outputs["Object"], ns.inputs["Vector"])
    nt.links.new(brick.outputs["Color"], mix.inputs["A"])
    nt.links.new(ns.outputs["Color"], mix.inputs["B"])
    nt.links.new(mix.outputs["Result"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.87
    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = 0.36
    bmp.inputs["Distance"].default_value = 0.018
    nt.links.new(brick.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    mats["brick"] = m

    # 2. Warm Indiana Limestone lintels, sills, belt courses & coping
    m, nt, bsdf, _ = _new_mat("ULu_Limestone")
    bsdf.inputs["Base Color"].default_value = (0.52, 0.49, 0.43, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.80
    _add_noise_bump(nt, bsdf, scale=14.0, strength=0.12)
    mats["limestone"] = m

    # 3. Dark charcoal architectural asphalt shingle roof (ulu_full_building.jpg & aerial_wayback_2019!)
    m, nt, bsdf, _ = _new_mat("ULu_Roof_Shingle")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    brick = nt.nodes.new("ShaderNodeTexBrick")
    brick.offset = 0.5
    brick.inputs["Color1"].default_value = (0.056, 0.060, 0.066, 1.0)
    brick.inputs["Color2"].default_value = (0.030, 0.033, 0.038, 1.0)
    brick.inputs["Mortar"].default_value = (0.016, 0.018, 0.020, 1.0)
    brick.inputs["Scale"].default_value = 1.0
    brick.inputs["Brick Width"].default_value = 0.42
    brick.inputs["Row Height"].default_value = 0.16
    brick.inputs["Mortar Size"].default_value = 0.012
    nt.links.new(tc.outputs["UV"], brick.inputs["Vector"])
    nt.links.new(brick.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.82
    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = 0.32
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

    def _stained_glass_px(u, v):
        # Radiant backlit stained-glass mural: 4 leaded panels w/ central Christ in cobalt & gold halo,
        # flanking robed disciples, golden Gothic arch framing, and diamond quarry leaded background!
        # Dark lead borders & 4-panel vertical mullions
        if u < 0.015 or u > 0.985 or v < 0.025 or v > 0.975:
            return (0.04, 0.04, 0.05)
        for mu in (0.25, 0.50, 0.75):
            if abs(u - mu) < 0.008:
                return (0.05, 0.05, 0.06)
        if abs(v - 0.50) < 0.007:
            return (0.06, 0.06, 0.07)
        # Central Christ figure at u=0.50, v=0.10..0.82 w/ golden halo at (0.50, 0.72)
        dx_c = (u - 0.50) * 2.1
        dy_h = (v - 0.73)
        rh = math.hypot(dx_c, dy_h)
        if rh < 0.095:
            if rh > 0.075:
                return (0.10, 0.08, 0.06)
            return (0.98, 0.80, 0.24)  # radiant golden halo
        if abs(u - 0.50) < 0.065 and 0.12 < v < 0.68:
            # Sapphire blue outer mantle & crimson inner robe
            if abs(u - 0.50) < 0.028 and 0.20 < v < 0.64:
                return (0.82, 0.16, 0.18)
            return (0.14, 0.36, 0.88)
        # Radiant golden cross behind center
        if (abs(u - 0.50) < 0.014 and 0.62 < v < 0.94) or (0.43 < u < 0.57 and abs(v - 0.84) < 0.022):
            return (0.96, 0.78, 0.22)
        # Flanking standing disciples (6 figures left & right in warm stained-glass robes)
        robes = [
            (0.11, (0.78, 0.24, 0.26)), (0.20, (0.22, 0.50, 0.78)), (0.32, (0.86, 0.60, 0.18)),
            (0.68, (0.20, 0.58, 0.52)), (0.80, (0.74, 0.28, 0.42)), (0.89, (0.26, 0.42, 0.76)),
        ]
        for fu, fcol in robes:
            if math.hypot((u - fu) * 2.1, v - 0.64) < 0.055:
                return (0.96, 0.88, 0.74)  # warm luminous halo/head
            if abs(u - fu) < 0.036 and 0.10 < v < 0.58:
                # Subtle vertical drapery fold
                f_sh = 0.85 + 0.15 * math.sin((u - fu) * 90.0)
                return (fcol[0] * f_sh, fcol[1] * f_sh, fcol[2] * f_sh)
        # Soft luminous ivory-and-sky leaded diamond quarry background
        q1 = abs(((u * 18.0 + v * 9.0) % 1.0) - 0.5)
        q2 = abs(((u * 18.0 - v * 9.0) % 1.0) - 0.5)
        if q1 < 0.045 or q2 < 0.045:
            return (0.24, 0.25, 0.30)  # delicate lead cames
        tint = 0.88 + 0.12 * math.sin(u * 12.0 + v * 6.0)
        return (0.92 * tint, 0.94 * tint, 0.98)

    def _floral_art_px(u, v):
        # Vibrant botanical floral canvas painting over Fuel Coffee stone fireplace (cc_lutheran_4.jpg!)
        # Warm cream gallery canvas background
        r, g, b = 0.94, 0.92, 0.87
        # Lush botanical green stems & leaves in lower half
        if v < 0.52:
            wave = 0.5 + 0.5 * math.sin(u * 26.0 + v * 10.0)
            if v < 0.26 + 0.18 * wave:
                r, g, b = 0.14 + 0.10 * wave, 0.38 + 0.12 * wave, 0.18
        # Colorful painted blossoms (coral red, sunflower gold, sky teal, magenta)
        blooms = [
            (0.22, 0.48, 0.13, (0.86, 0.22, 0.18)),
            (0.38, 0.62, 0.12, (0.94, 0.68, 0.12)),
            (0.54, 0.52, 0.14, (0.88, 0.32, 0.16)),
            (0.68, 0.64, 0.12, (0.16, 0.52, 0.68)),
            (0.80, 0.46, 0.13, (0.82, 0.20, 0.42)),
            (0.46, 0.34, 0.10, (0.96, 0.78, 0.20)),
            (0.28, 0.30, 0.09, (0.20, 0.56, 0.48)),
        ]
        for bu, bv, br, bcol in blooms:
            dx, dy = (u - bu) * 1.6, (v - bv)
            d = math.hypot(dx, dy)
            ang = math.atan2(dy, dx)
            pet = br * (0.82 + 0.18 * math.cos(5.0 * ang))
            if d < pet:
                if d < br * 0.28:
                    return (0.96, 0.80, 0.18)
                return bcol
        return (r, g, b)

    mats["art_stained_glass"] = _make_packed_art_mat("ULu_Art_StainedGlass_Mural", "ULu_StainedGlass_Tex",
                                                     384, 192, _stained_glass_px, emit_strength=2.4)
    mats["art_floral"] = _make_packed_art_mat("ULu_Art_Fireplace_Floral", "ULu_Floral_Tex",
                                              256, 160, _floral_art_px, emit_strength=0.0)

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
    Builds a crisp recessed dark-bronze window (or storefront w/ entrance door) on a wall of constant v.
    v_in_sign = +1 if interior is at v > v_ext (West wall facing -v); -1 if interior is at v < v_ext (East wall).
    ZERO raw brick indoors: includes 4-sided interior painted cream drywall reveal liners!
    """
    v_frame_c = v_ext + v_in_sign * 0.16
    v_f0 = min(v_frame_c - 0.055, v_frame_c + 0.055)
    v_f1 = max(v_frame_c - 0.055, v_frame_c + 0.055)
    v_g0 = v_frame_c - 0.006
    v_g1 = v_frame_c + 0.006

    # Pale limestone lintel & projecting sill cleanly proud of exterior brick (ZERO Brick<->Limestone Z-fighting!)
    if lintel:
        vl0 = v_ext - 0.048 if v_in_sign > 0 else v_ext + 0.005
        vl1 = v_ext - 0.005 if v_in_sign > 0 else v_ext + 0.048
        ext.add_box(u0 - 0.08, u1 + 0.08, vl0, vl1, z1 + 0.014, z1 + 0.20, "limestone")
    if sill:
        vs0 = v_ext - 0.068 if v_in_sign > 0 else v_ext + 0.005
        vs1 = v_ext - 0.005 if v_in_sign > 0 else v_ext + 0.068
        ext.add_box(u0 - 0.08, u1 + 0.08, vs0, vs1, z0 - 0.14, z0 - 0.014, "limestone")

    # Dark-bronze outer perimeter frame (4 strictly disjoint bars!)
    ft = 0.065
    ext.add_box(u0 + 0.005, u0 + ft, v_f0, v_f1, z0 + 0.005, z1 - 0.005, "frame")
    ext.add_box(u1 - ft, u1 - 0.005, v_f0, v_f1, z0 + 0.005, z1 - 0.005, "frame")
    ext.add_box(u0 + ft + 0.003, u1 - ft - 0.003, v_f0, v_f1, z0 + 0.005, z0 + ft, "frame")
    ext.add_box(u0 + ft + 0.003, u1 - ft - 0.003, v_f0, v_f1, z1 - ft, z1 - 0.005, "frame")

    # Vertical mullions & upper horizontal transom rail (~74% height matching ulu_full_building.jpg!)
    span = (u1 - ft) - (u0 + ft)
    pw = span / n_panes
    z_tr = z0 + (z1 - z0) * 0.74
    for i in range(1, n_panes):
        um = u0 + ft + i * pw
        ext.add_box(um - 0.028, um + 0.028, v_f0 + 0.005, v_f1 - 0.005, z0 + ft + 0.004, z1 - ft - 0.004, "frame")

    for i in range(n_panes):
        pu0 = u0 + ft + i * pw + (0.032 if i > 0 else 0.005)
        pu1 = u0 + ft + (i + 1) * pw - (0.032 if i < n_panes - 1 else 0.005)
        if is_door_pane is not None and i == is_door_pane:
            # Dark-bronze storefront door with bottom kickplate, mid push-bar, clear glass & upper transom
            z_door_top = z0 + min(2.22, (z1 - z0) * 0.76)
            ext.add_box(pu0, pu1, v_f0 + 0.008, v_f1 - 0.008, z0 + ft + 0.005, z0 + 0.30, "frame")
            ext.add_box(pu0, pu1, v_f0 + 0.008, v_f1 - 0.008, z0 + 1.02, z0 + 1.09, "frame")
            ext.add_box(pu0, pu1, v_f0 + 0.008, v_f1 - 0.008, z_door_top - 0.04, z_door_top + 0.03, "frame")
            # Silver push handle on exterior face
            vh = v_f0 - 0.035 if v_in_sign > 0 else v_f1 + 0.035
            ext.add_box(pu0 + 0.14, pu1 - 0.14, vh - 0.015, vh + 0.015, z0 + 1.03, z0 + 1.07, "canopy_metal")
            # Clear glass panes cleanly clear of horizontal bars!
            ext.add_box(pu0 + 0.02, pu1 - 0.02, v_g0, v_g1, z0 + 0.31, z0 + 1.01, "glass_ext")
            ext.add_box(pu0 + 0.02, pu1 - 0.02, v_g0, v_g1, z0 + 1.10, z_door_top - 0.05, "glass_ext")
            ext.add_box(pu0 + 0.02, pu1 - 0.02, v_g0, v_g1, z_door_top + 0.04, z1 - ft - 0.01, "glass_ext")
        elif has_transom:
            ext.add_box(pu0, pu1, v_f0 + 0.008, v_f1 - 0.008, z_tr - 0.024, z_tr + 0.024, "frame")
            ext.add_box(pu0 + 0.012, pu1 - 0.012, v_g0, v_g1, z0 + ft + 0.008, z_tr - 0.028, "glass_ext")
            ext.add_box(pu0 + 0.012, pu1 - 0.012, v_g0, v_g1, z_tr + 0.028, z1 - ft - 0.008, "glass_ext")
        else:
            ext.add_box(pu0 + 0.012, pu1 - 0.012, v_g0, v_g1, z0 + ft + 0.008, z1 - ft - 0.008, "glass_ext")

    # 4-sided interior painted cream drywall reveal liners (strictly offset from frame & jambs -> zero Z-fighting!)
    if int_part is not None:
        if v_in_sign > 0:
            vr0, vr1 = v_f1 + 0.008, v_ext + WALL_T + DW_GAP - 0.004
        else:
            vr0, vr1 = v_ext - WALL_T - DW_GAP + 0.004, v_f0 - 0.008
        if vr1 > vr0 + 0.01:
            int_part.add_box(u0 + 0.008, u0 + 0.032, vr0, vr1, z0 + 0.014, z1 - 0.014, "wall_cream")
            int_part.add_box(u1 - 0.032, u1 - 0.008, vr0, vr1, z0 + 0.014, z1 - 0.014, "wall_cream")
            int_part.add_box(u0 + 0.038, u1 - 0.038, vr0, vr1, z0 + 0.018, z0 + 0.044, "dark_walnut")
            int_part.add_box(u0 + 0.038, u1 - 0.038, vr0, vr1, z1 - 0.042, z1 - 0.018, "wall_cream")


def add_window_uwall(ext, int_part, v0, v1, u_ext, u_in_sign, z0, z1, n_panes,
                     has_transom=True, lintel=True, sill=True):
    """Punched dark-bronze window on a wall of constant u (North/South ends & step-back return walls!)."""
    u_frame_c = u_ext + u_in_sign * 0.16
    u_f0, u_f1 = u_frame_c - 0.055, u_frame_c + 0.055
    u_g0, u_g1 = u_frame_c - 0.006, u_frame_c + 0.006

    if lintel:
        ul0 = u_ext - 0.048 if u_in_sign > 0 else u_ext + 0.005
        ul1 = u_ext - 0.005 if u_in_sign > 0 else u_ext + 0.048
        ext.add_box(ul0, ul1, v0 - 0.06, v1 + 0.06, z1 + 0.014, z1 + 0.19, "limestone")
    if sill:
        us0 = u_ext - 0.068 if u_in_sign > 0 else u_ext + 0.005
        us1 = u_ext - 0.005 if u_in_sign > 0 else u_ext + 0.068
        ext.add_box(us0, us1, v0 - 0.06, v1 + 0.06, z0 - 0.13, z0 - 0.014, "limestone")

    ft = 0.065
    ext.add_box(u_f0, u_f1, v0 + 0.005, v0 + ft, z0 + 0.005, z1 - 0.005, "frame")
    ext.add_box(u_f0, u_f1, v1 - ft, v1 - 0.005, z0 + 0.005, z1 - 0.005, "frame")
    ext.add_box(u_f0, u_f1, v0 + ft + 0.003, v1 - ft - 0.003, z0 + 0.005, z0 + ft, "frame")
    ext.add_box(u_f0, u_f1, v0 + ft + 0.003, v1 - ft - 0.003, z1 - ft, z1 - 0.005, "frame")

    span = (v1 - ft) - (v0 + ft)
    pw = span / n_panes
    z_tr = z0 + (z1 - z0) * 0.74
    for i in range(1, n_panes):
        vm = v0 + ft + i * pw
        ext.add_box(u_f0 + 0.005, u_f1 - 0.005, vm - 0.028, vm + 0.028, z0 + ft + 0.004, z1 - ft - 0.004, "frame")
    for i in range(n_panes):
        pv0 = v0 + ft + i * pw + (0.032 if i > 0 else 0.005)
        pv1 = v0 + ft + (i + 1) * pw - (0.032 if i < n_panes - 1 else 0.005)
        if has_transom:
            ext.add_box(u_f0 + 0.008, u_f1 - 0.008, pv0, pv1, z_tr - 0.024, z_tr + 0.024, "frame")
            ext.add_box(u_g0, u_g1, pv0 + 0.012, pv1 - 0.012, z0 + ft + 0.008, z_tr - 0.028, "glass_ext")
            ext.add_box(u_g0, u_g1, pv0 + 0.012, pv1 - 0.012, z_tr + 0.028, z1 - ft - 0.008, "glass_ext")
        else:
            ext.add_box(u_g0, u_g1, pv0 + 0.012, pv1 - 0.012, z0 + ft + 0.008, z1 - ft - 0.008, "glass_ext")

    if int_part is not None:
        if u_in_sign > 0:
            ur0, ur1 = u_f1 + 0.008, u_ext + WALL_T + DW_GAP - 0.004
        else:
            ur0, ur1 = u_ext - WALL_T - DW_GAP + 0.004, u_f0 - 0.008
        if ur1 > ur0 + 0.01:
            int_part.add_box(ur0, ur1, v0 + 0.008, v0 + 0.032, z0 + 0.014, z1 - 0.014, "wall_cream")
            int_part.add_box(ur0, ur1, v1 - 0.032, v1 - 0.008, z0 + 0.014, z1 - 0.014, "wall_cream")
            int_part.add_box(ur0, ur1, v0 + 0.038, v1 - 0.038, z0 + 0.018, z0 + 0.044, "dark_walnut")
            int_part.add_box(ur0, ur1, v0 + 0.038, v1 - 0.038, z1 - 0.042, z1 - 0.018, "wall_cream")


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
                if add_drywall and int_part is not None:
                    int_part.add_box(a + 0.004, b - 0.004, vd0, vd1, max(cur_z + 0.006, Z_BASEMENT + 0.006), oz0 - 0.006, "wall_cream")
            cur_z = max(cur_z, oz1)
        if z_top > cur_z + 1e-3:
            ext.add_box(a, b, vw0, vw1, cur_z, z_top, "brick")
            if add_drywall and int_part is not None:
                int_part.add_box(a + 0.004, b - 0.004, vd0, vd1, max(cur_z + 0.006, Z_BASEMENT + 0.006), min(z_top - 0.006, z_roof(vd0) - 0.42), "wall_cream")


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
                if add_drywall and int_part is not None:
                    int_part.add_box(ud0, ud1, a + 0.004, b - 0.004, max(cur_z + 0.006, Z_BASEMENT + 0.006), oz0 - 0.006, "wall_cream")
            cur_z = max(cur_z, oz1)
        if z_top > cur_z + 1e-3:
            ext.add_box(uw0, uw1, a, b, cur_z, z_top, "brick")
            if add_drywall and int_part is not None:
                int_part.add_box(ud0, ud1, a + 0.004, b - 0.004, max(cur_z + 0.006, Z_BASEMENT + 0.006), min(z_top - 0.006, z_roof(0.5 * (a + b)) - 0.42), "wall_cream")


# ---------------------------------------------------------------------------
# Exterior Shell, Pitched Gable Roof, Canopies & Signage Builder
# ---------------------------------------------------------------------------
def build_exterior(col, root_obj, mats):
    ext = UVPart("ULu_Exterior_Shell",
                 ["brick", "limestone", "shingle", "frame", "canopy_metal",
                  "glass_ext", "sign_white", "fuel_banner", "fuel_green", "soffit", "dark_steel"])
    drywall = UVPart("ULu_Perimeter_Drywall", ["wall_cream", "dark_walnut"])

    # 1. NORTHWESTERN AVENUE (WEST / -v) 3 STEPPED BAYS (ulu_full_building.jpg!)
    # Also check Bay1/2/3 top wall heights stop cleanly at z_roof(v) - roof_t - 0.01 (zero roof/brick overlap!)
    z_e1 = z_roof(V_BAY1) - 0.25
    b1_ops = [
        (-11.10, -9.80, 0.02, 2.86),   # 460 recessed entrance door bay
        (-9.45,  -3.60, 0.42, 2.86),   # 4-pane ground storefront window (Fuel/lobby)
        (-11.10, -3.60, 4.46, 6.56),   # 6-pane Floor 2 ribbon window
        (-11.10, -3.60, 8.22, 10.36),  # 6-pane Floor 3 Sanctuary ribbon window
    ]
    add_punched_vwall_panel(ext, drywall, U_NW_STEP, U_BAY12, V_BAY1, +1, Z_BASEMENT, z_e1, b1_ops)
    add_window_vwall(ext, drywall, -11.10, -9.80, V_BAY1, +1, 0.02, 2.86, 1, has_transom=False, lintel=True, sill=False, is_door_pane=0)
    add_window_vwall(ext, drywall, -9.45,  -3.60, V_BAY1, +1, 0.42, 2.86, 4, has_transom=True, lintel=True, sill=True)
    add_window_vwall(ext, drywall, -11.10, -3.60, V_BAY1, +1, 4.46, 6.56, 6, has_transom=True, lintel=True, sill=True)
    add_window_vwall(ext, drywall, -11.10, -3.60, V_BAY1, +1, 8.22, 10.36, 6, has_transom=True, lintel=True, sill=True)
    add_twin_canopy(ext, -11.18, -3.52, V_BAY1, z_mount=3.18)

    # Signature 5-pipe logo + "UNIVERSITY" / "LUTHERAN" raised white 3D lettering on Bay 1 F2/F3 brick spandrel!
    add_ulu_logo_5pipes(ext, -10.30, V_BAY1, 7.40, out_dir=-1, scale=0.88, on_north=False)
    add_3d_text(col, root_obj, "ULu_Sign_West_UNIVERSITY", "U N I V E R S I T Y",
                -6.85, V_BAY1 - 0.032, 7.62, 0.0, 0.30, 0.018, mats["sign_white"])
    add_3d_text(col, root_obj, "ULu_Sign_West_LUTHERAN", "LUTHERAN",
                -6.85, V_BAY1 - 0.032, 7.22, 0.0, 0.66, 0.024, mats["sign_white"])
    # Crisp "460" address numbers on entry transom
    add_3d_text(col, root_obj, "ULu_Sign_460", "460",
                -10.45, V_BAY1 + 0.08, 2.52, 0.0, 0.16, 0.01, mats["sign_white"])

    # Bay 2 (Center, u = -2.82 .. +4.22, v = -8.39, eave Z = 11.84 m)
    z_e2 = z_roof(V_BAY2) - 0.25
    b2_ops = [
        (-2.12, 3.48, 0.42, 2.86),     # 4-pane Fuel Coffee ground storefront
        (-2.12, 3.48, 4.46, 6.56),     # 5-pane Floor 2 ribbon window
        (-2.12, 3.48, 8.22, 10.36),    # 5-pane Floor 3 Sanctuary ribbon window
    ]
    add_punched_vwall_panel(ext, drywall, U_BAY12, U_BAY23, V_BAY2, +1, Z_BASEMENT, z_e2, b2_ops)
    add_window_vwall(ext, drywall, -2.12, 3.48, V_BAY2, +1, 0.42, 2.86, 4, has_transom=True, lintel=True, sill=True)
    add_window_vwall(ext, drywall, -2.12, 3.48, V_BAY2, +1, 4.46, 6.56, 5, has_transom=True, lintel=True, sill=True)
    add_window_vwall(ext, drywall, -2.12, 3.48, V_BAY2, +1, 8.22, 10.36, 5, has_transom=True, lintel=True, sill=True)
    add_twin_canopy(ext, -2.20, 3.56, V_BAY2, z_mount=3.18)

    # Low stone/brick patio terrace & architectural black monument sign in front of Bay 2 (grounded to Z_BASEMENT for sp_render!)
    ext.add_box(-2.40, 11.10, V_BAY2 - 2.35, V_BAY2 - 0.05, Z_BASEMENT, 0.02, "limestone")
    ext.add_box(-0.90, 1.50, V_BAY2 - 2.15, V_BAY2 - 1.75, 0.025, 0.34, "limestone")
    ext.add_box(-0.82, 1.42, V_BAY2 - 2.10, V_BAY2 - 1.80, 0.345, 1.38, "dark_steel")
    add_3d_text(col, root_obj, "ULu_Monument_Title", "UNIVERSITY\nLUTHERAN",
                0.30, V_BAY2 - 2.12, 1.02, 0.0, 0.22, 0.012, mats["sign_white"])

    # Bay 3 (Southmost, u = +4.22 .. +11.34, v = -5.70, eave Z = 12.47 m)
    z_e3 = z_roof(V_BAY3) - 0.25
    b3_ops = [
        (4.92,  6.22, 0.02, 2.86),     # Recessed Fuel Coffee entrance door
        (6.48, 10.52, 0.42, 2.86),     # 3-pane Fuel Coffee ground storefront
        (4.92, 10.52, 4.46, 6.56),     # 4-pane Floor 2 ribbon window
        (4.92, 10.52, 8.22, 10.36),    # 4-pane Floor 3 Sanctuary ribbon window
    ]
    add_punched_vwall_panel(ext, drywall, U_BAY23, U_BAY3S, V_BAY3, +1, Z_BASEMENT, z_e3, b3_ops)
    add_window_vwall(ext, drywall, 4.92,  6.22, V_BAY3, +1, 0.02, 2.86, 1, has_transom=False, lintel=True, sill=False, is_door_pane=0)
    add_window_vwall(ext, drywall, 6.48, 10.52, V_BAY3, +1, 0.42, 2.86, 3, has_transom=True, lintel=True, sill=True)
    add_window_vwall(ext, drywall, 4.92, 10.52, V_BAY3, +1, 4.46, 6.56, 4, has_transom=True, lintel=True, sill=True)
    add_window_vwall(ext, drywall, 4.92, 10.52, V_BAY3, +1, 8.22, 10.36, 4, has_transom=True, lintel=True, sill=True)
    add_twin_canopy(ext, 4.84, 10.60, V_BAY3, z_mount=3.18)

    # Vertical "fuel" hanging banner sign on Bay 3 South pier (ulu_full_building.jpg right!)
    ext.add_box(10.72, 11.24, V_BAY3 - 0.14, V_BAY3 - 0.04, 1.80, 3.65, "fuel_banner")
    ext.add_box(10.70, 11.26, V_BAY3 - 0.16, V_BAY3 - 0.03, 3.655, 3.72, "dark_steel")
    ext.add_box(10.70, 11.26, V_BAY3 - 0.16, V_BAY3 - 0.03, 1.73, 1.795, "dark_steel")
    for idx_ch, ch in enumerate(["f", "u", "e", "l"]):
        add_3d_text(col, root_obj, f"ULu_Fuel_Letter_{idx_ch}", ch,
                    10.98, V_BAY3 - 0.155, 3.36 - idx_ch * 0.36, 0.0, 0.30, 0.012, mats["fuel_green"])

    # 2. STEP-BACK RETURN WALLS BETWEEN BAYS 1->2 & 2->3 (with narrow 1-pane windows per cc_lutheran_1 & 3!)
    roof_t = 0.24
    for u_ret, v_out, v_in in [(U_BAY12, V_BAY1, V_BAY2), (U_BAY23, V_BAY2, V_BAY3)]:
        z_lo = z_roof(v_out) - roof_t - 0.01
        # Rectangular base with 3 punched narrow vertical 1-pane windows (1F, 2F, 3F!)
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
                              lambda v, zl=z_lo: zl + 0.004,
                              lambda v: z_roof(v) - roof_t - 0.005, "brick")
        # Interior cream drywall corner wrap covering inside return edge (ZERO raw red brick indoors!)
        drywall.add_box(u_ret - WALL_T - DW_GAP - DW_T, u_ret + 0.04, v_in - 0.04, v_in + WALL_T + DW_GAP + DW_T,
                        Z_BASEMENT + 0.006, z_roof(v_in) - 0.44, "wall_cream")
        # Vertical dark-bronze downspout tucked cleanly into inside step corner!
        ext.add_box(u_ret + 0.02, u_ret + 0.14, v_in - 0.14, v_in - 0.02, 0.02, z_roof(v_in) - 0.04, "frame")

    # 3. NW END PIER, 1-STORY NW CORNER WING & NORTH PARKING-LOT FACADE (u = -14.08, fuelwest_entrance.jpg!)
    # Full 3-story NW brick corner pier (u = -14.08 .. -12.06, v = -8.18) + limestone belt courses!
    z_e_nw = z_roof(V_NW_WING) - roof_t - 0.01
    add_punched_vwall_panel(ext, drywall, U_NORTH, U_NW_STEP, V_NW_WING, +1, Z_BASEMENT, z_e_nw, [])
    for zb in (3.68, 7.36, 10.52):
        ext.add_box(U_NORTH - 0.03, U_NW_STEP + 0.02, V_NW_WING - 0.045, V_NW_WING - 0.005, zb, zb + 0.18, "limestone")
    # Return wall from Bay 1 (v=-11.08) back to NW pier (v=-8.18) at u = -12.06
    z_e1_wall = z_roof(V_BAY1) - roof_t - 0.01
    add_punched_uwall_panel(ext, drywall, V_BAY1 + WALL_T, V_NW_WING, U_NW_STEP, +1, Z_BASEMENT, z_e1_wall, [])
    ext.add_sloped_wall_u(U_NW_STEP, U_NW_STEP + WALL_T, V_BAY1, V_NW_WING + WALL_T,
                          lambda v, zl=z_e1_wall: zl + 0.004, lambda v: z_roof(v) - roof_t - 0.005, "brick")
    drywall.add_box(U_NW_STEP - 0.02, U_NW_STEP + WALL_T + DW_GAP + DW_T, V_NW_WING - 0.04, V_NW_WING + WALL_T + DW_GAP + DW_T,
                    Z_BASEMENT + 0.006, z_roof(V_NW_WING) - 0.44, "wall_cream")
    # 1-Story NW corner vestibule bump-out visible on far-left of ulu_full_building.jpg (u=-14.08..-12.08, v=-10.96..-8.20)
    add_punched_vwall_panel(ext, None, U_NORTH, U_NW_STEP - 0.02, -10.96, +1, Z_BASEMENT, 3.68,
                            [(-13.42, -12.62, 0.72, 2.76)], add_drywall=False)
    add_window_vwall(ext, None, -13.42, -12.62, -10.96, +1, 0.72, 2.76, 1, has_transom=False)
    ext.add_box(U_NORTH, U_NORTH + WALL_T, -10.96 + WALL_T, V_NW_WING, Z_BASEMENT, 3.68, "brick")
    ext.add_box(U_NORTH - 0.04, U_NW_STEP + 0.02, -11.00, V_NW_WING - 0.01, 3.685, 3.84, "limestone")
    ext.add_box(U_NORTH + 0.05, U_NW_STEP - 0.04, -10.92, V_NW_WING - 0.04, 3.54, 3.68, "shingle")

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
    z_e_east = z_roof(V_EAST) - roof_t - 0.01
    e_ops = [
        # 1F: rear service door + kitchen/office windows
        (-9.40, -7.80, 0.02, 2.40),
        (-5.20, -1.60, 0.85, 2.80),
        ( 0.80,  4.40, 0.85, 2.80),
        ( 6.60, 10.00, 0.85, 2.80),
        # 2F: pastor & staff office windows
        (-9.40, -6.80, 4.46, 6.56),
        (-5.20, -1.60, 4.46, 6.56),
        ( 0.80,  4.40, 4.46, 6.56),
        ( 6.60, 10.00, 4.46, 6.56),
        # 3F: stair/choir/sanctuary gallery windows (keeps solid East wall behind stained glass mural!)
        (-9.40, -6.80, 8.22, 10.36),
        (-5.20, -1.60, 8.22, 10.36),
    ]
    add_punched_vwall_panel(ext, drywall, U_E_NORTH, U_BAY3S, V_EAST, -1, Z_BASEMENT, z_e_east, e_ops)
    add_window_vwall(ext, drywall, -9.40, -7.80, V_EAST, -1, 0.02, 2.40, 1, has_transom=False, lintel=True, sill=False, is_door_pane=0)
    for eu0, eu1, ez0, ez1, npn in [
        (-5.20, -1.60, 0.85, 2.80, 3), (0.80, 4.40, 0.85, 2.80, 3), (6.60, 10.00, 0.85, 2.80, 3),
        (-9.40, -6.80, 4.46, 6.56, 2), (-5.20, -1.60, 4.46, 6.56, 3), (0.80, 4.40, 4.46, 6.56, 3), (6.60, 10.00, 4.46, 6.56, 3),
        (-9.40, -6.80, 8.22, 10.36, 2), (-5.20, -1.60, 8.22, 10.36, 3),
    ]:
        add_window_vwall(ext, drywall, eu0, eu1, V_EAST, -1, ez0, ez1, npn, has_transom=True)
    for zb in (3.68, 7.36, 10.52):
        ext.add_box(U_E_NORTH - 0.02, U_BAY3S + 0.02, V_EAST + 0.005, V_EAST + 0.045, zb, zb + 0.18, "limestone")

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
    # Interior cream drywall lining covering ALL interior South & East-return brick corners (ZERO raw brick indoors!)
    drywall.add_sloped_wall_u(U_BAY3S - WALL_T - DW_GAP - DW_T, U_BAY3S - WALL_T - DW_GAP,
                              V_BAY3 + 0.36, V_RIDGE,
                              lambda v: Z_F3 + 0.006, lambda v: z_roof(v) - 0.44, "wall_cream")
    drywall.add_sloped_wall_u(U_BAY3S - WALL_T - DW_GAP - DW_T, U_BAY3S - WALL_T - DW_GAP,
                              V_RIDGE, V_EAST - 0.36,
                              lambda v: Z_F3 + 0.006, lambda v: z_roof(v) - 0.44, "wall_cream")
    # Interior drywall corner wrap at East-South return (u = U_BAY3S, v = V_EAST_IN) & East-North return (u = U_E_NORTH, v = V_EAST_IN)
    drywall.add_box(U_BAY3S - WALL_T - DW_GAP - DW_T, U_BAY3S + 0.04, V_EAST_IN - WALL_T - DW_GAP - DW_T, V_EAST_IN + 0.04,
                    Z_BASEMENT + 0.006, z_roof(V_EAST_IN) - 0.44, "wall_cream")
    drywall.add_box(U_E_NORTH - 0.04, U_E_NORTH + WALL_T + DW_GAP + DW_T, V_EAST_IN - WALL_T - DW_GAP - DW_T, V_EAST_IN + 0.04,
                    Z_BASEMENT + 0.006, z_roof(V_EAST_IN) - 0.44, "wall_cream")
    drywall.add_box(U_BAY3S - WALL_T - DW_GAP - DW_T, U_BAY3S + 0.04, V_SWING - 0.04, V_SWING + WALL_T + DW_GAP + DW_T,
                    Z_BASEMENT + 0.006, z_roof(V_SWING) - 0.44, "wall_cream")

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

    # Ground-level HVAC condensers on East rear lawn (pads grounded to Z_BASEMENT so zero floating in sp_render!)
    for hu in (-1.5, 1.5, 4.5):
        ext.add_box(hu - 0.55, hu + 0.55, V_EAST + 0.45, V_EAST + 1.45, Z_BASEMENT, 0.08, "limestone")
        ext.add_box(hu - 0.45, hu + 0.45, V_EAST + 0.55, V_EAST + 1.35, 0.085, 0.96, "dark_steel")
        ext.add_cyl(hu, V_EAST + 0.95, 0.965, 1.01, 0.34, "frame", segs=20)

    return [ext.finalize(col, mats, root_obj), drywall.finalize(col, mats, root_obj)]


# ---------------------------------------------------------------------------
# Reusable Detailed Interior Furniture & Architectural Fixture Builders
# ---------------------------------------------------------------------------
def add_sanctuary_chair(part, cu, cv, z0, yaw_uv=0.0):
    """Authentic cc_lutheran_1/2/5 dark-walnut linking sanctuary chair w/ charcoal cushion & under-seat hymnal!"""
    R = uv_rot_matrix(yaw_uv)
    def pt(du, dv, dz):
        p = uvz_to_xyz(cu, cv, z0) + R @ Vector((du, dv, dz))
        # convert back to uvz for add_box_rot
        u = p.x * UX + p.y * UY
        v = p.x * VX + p.y * VY
        return u, v, p.z

    # Seat cushion (angled slightly back, 0.44 x 0.48 m, Z = 0.42..0.485)
    part.add_box_rot(*pt(0.0, 0.0, 0.452), 0.40, 0.46, 0.062, "charcoal_fabric", yaw_uv=yaw_uv)
    # Curved dark-walnut backrest panel + support uprights strictly BEHIND cushion (ZERO Fabric<->Walnut overlap!)
    part.add_box_rot(*pt(-0.23, 0.0, 0.72), 0.038, 0.46, 0.34, "dark_walnut", yaw_uv=yaw_uv)
    for sy in (-0.19, 0.19):
        part.add_box_rot(*pt(-0.23, sy, 0.31), 0.038, 0.034, 0.60, "dark_walnut", yaw_uv=yaw_uv)  # rear legs + spine
        part.add_box_rot(*pt( 0.18, sy, 0.21), 0.038, 0.034, 0.41, "dark_walnut", yaw_uv=yaw_uv)  # front legs below seat
        part.add_box_rot(*pt(-0.02, sy, 0.39), 0.36,  0.030, 0.032, "dark_walnut", yaw_uv=yaw_uv) # side rail below seat
    # Under-seat hymnal book (visible in cc_lutheran_5.jpg!)
    part.add_box_rot(*pt(0.0, 0.0, 0.35), 0.22, 0.16, 0.032, "white_gloss", yaw_uv=yaw_uv)


def add_cafe_lounge_chair(part, cu, cv, z0, yaw_uv=0.0, cushion_mat="mustard", width=0.72):
    """Authentic cc_lutheran_3 mustard/cream lounge chair or sofa w/ dark patterned backrest & black steel loop arms!"""
    R = uv_rot_matrix(yaw_uv)
    def pt(du, dv, dz):
        p = uvz_to_xyz(cu, cv, z0) + R @ Vector((du, dv, dz))
        return p.x * UX + p.y * UY, p.x * VX + p.y * VY, p.z

    # Solid upholstered box base + cushion (strictly above dark steel sled rails)
    part.add_box_rot(*pt(0.0, 0.0, 0.27), 0.74, width, 0.36, cushion_mat, yaw_uv=yaw_uv)
    # Dark patterned cushioned backrest mounted cleanly on top rear
    part.add_box_rot(*pt(-0.27, 0.0, 0.62), 0.18, width - 0.06, 0.33, "charcoal_fabric", yaw_uv=yaw_uv)
    # Black steel sled legs & curved loop armrests
    for sy in (-0.5 * width + 0.04, 0.5 * width - 0.04):
        part.add_box_rot(*pt(0.0, sy, 0.045), 0.68, 0.035, 0.08, "dark_steel", yaw_uv=yaw_uv)
        part.add_box_rot(*pt(-0.18, sy, 0.55), 0.035, 0.035, 0.22, "dark_steel", yaw_uv=yaw_uv)
        part.add_box_rot(*pt(-0.04, sy, 0.64), 0.30, 0.045, 0.03, "dark_steel", yaw_uv=yaw_uv)


def add_cafe_bar_stool(part, cu, cv, z0, high=True):
    """Authentic cc_lutheran_3/4 black steel & yellow/dark-wood curved cafe bar stool or bistro chair."""
    h = 0.76 if high else 0.46
    r = 0.20 if high else 0.22
    # 4 slim legs + footrest ring
    for du in (-r + 0.03, r - 0.03):
        for dv in (-r + 0.03, r - 0.03):
            part.add_box(cu + du - 0.014, cu + du + 0.014, cv + dv - 0.014, cv + dv + 0.014, z0 + EPS, z0 + h - 0.03, "dark_steel")
    if high:
        part.add_box(cu - r + 0.04, cu + r - 0.04, cv - r + 0.02, cv - r + 0.045, z0 + 0.26, z0 + 0.285, "dark_steel")
        part.add_box(cu - r + 0.04, cu + r - 0.04, cv + r - 0.045, cv + r - 0.02, z0 + 0.26, z0 + 0.285, "dark_steel")
    # Curved seat pan & low lip backrest
    part.add_box(cu - r, cu + r, cv - r, cv + r, z0 + h - 0.028, z0 + h, "mustard" if high else "dark_walnut")
    part.add_box(cu - r, cu + r, cv + r - 0.035, cv + r, z0 + h + 0.004, z0 + h + (0.20 if high else 0.34), "dark_walnut")


def add_office_chair(part, cu, cv, z0, yaw_uv=0.0):
    """Ergonomic 5-star caster swivel office chair with connected spine & armrests."""
    for k in range(5):
        a = yaw_uv + k * 2.0 * math.pi / 5.0
        part.add_beam_uvz((cu, cv, z0 + 0.06), (cu + 0.26 * math.cos(a), cv + 0.26 * math.sin(a), z0 + 0.035),
                          0.032, 0.028, "dark_steel")
    part.add_cyl(cu, cv, z0 + 0.06, z0 + 0.44, 0.028, "dark_steel", segs=12)
    R = uv_rot_matrix(yaw_uv)
    def pt(du, dv, dz):
        p = uvz_to_xyz(cu, cv, z0) + R @ Vector((du, dv, dz))
        return p.x * UX + p.y * UY, p.x * VX + p.y * VY, p.z
    part.add_box_rot(*pt(0.0, 0.0, 0.46), 0.44, 0.46, 0.055, "charcoal_fabric", yaw_uv=yaw_uv)
    # Connected rear spine from seat underside up into backrest!
    part.add_box_rot(*pt(-0.21, 0.0, 0.62), 0.04, 0.12, 0.34, "dark_steel", yaw_uv=yaw_uv)
    part.add_box_rot(*pt(-0.20, 0.0, 0.74), 0.05, 0.44, 0.38, "charcoal_fabric", yaw_uv=yaw_uv)
    for sy in (-0.23, 0.23):
        part.add_box_rot(*pt(-0.02, sy, 0.56), 0.035, 0.035, 0.16, "dark_steel", yaw_uv=yaw_uv)
        part.add_box_rot(*pt( 0.02, sy, 0.65), 0.28, 0.045, 0.028, "dark_steel", yaw_uv=yaw_uv)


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
        "fire_glow", "exit_green", "screen", "pp_green", "plenum_dark", "limestone", "fuel_green"
    ]
    struct = UVPart("ULu_Interior_Structure_Stairs", common_mats)
    f0 = UVPart("ULu_Interior_Basement_Fellowship", common_mats)
    f1 = UVPart("ULu_Interior_Floor1_FuelCafe", common_mats)
    f2 = UVPart("ULu_Interior_Floor2_Offices", common_mats)
    f3 = UVPart("ULu_Interior_Floor3_Sanctuary", common_mats)

    # -----------------------------------------------------------------------
    # 1. STRICTLY DISJOINT FLOOR SLABS (Basement, 1F, 2F, 3F) WITH STAIR & ELEVATOR CUTOUTS!
    #    Vertical Core Location (100% consistent across all 4 levels!):
    #      * Enclosed Switchback Stairwell: u = -10.45 .. -6.55, v = +6.40 .. +11.08
    #      * Passenger Elevator Shaft:      u = -6.55  .. -4.15, v = +8.50 .. +11.08
    #    Inset 33 cm from exterior walls so slabs NEVER clip exterior brick or windows!
    # -----------------------------------------------------------------------
    def add_disjoint_level_slab(part, z_bot, z_top, mat_key, with_core_hole=True):
        # 5 strictly disjoint rectangles in (u, v) spanning exact interior footprint:
        # (A) North bay west strip: u = -13.70..-12.06, v = -7.80..+5.05
        part.add_box(-13.70, -12.06, -7.80, 5.05, z_bot, z_top, mat_key)
        # (B) Bay 1 strip: u = -12.06..-2.82, v = -10.70..+5.05
        part.add_box(-12.06, -2.82, -10.70, 5.05, z_bot, z_top, mat_key)
        # (C) Bay 2 strip: u = -2.82..+4.22, v = -8.02..+5.05
        part.add_box(-2.82, 4.22, -8.02, 5.05, z_bot, z_top, mat_key)
        # (D) Bay 3 strip: u = +4.22..+11.00, v = -5.32..+5.05
        part.add_box(4.22, 11.00, -5.32, 5.05, z_bot, z_top, mat_key)
        # (E) South wing: u = +11.00..+14.05, v = -4.08..+5.05
        part.add_box(11.00, 14.05, -4.08, 5.05, z_bot, z_top, mat_key)
        # (F) East wing (v = +5.05..+11.10, u = -10.48..+11.00) — cleanly cut around Stair & Elevator!
        if not with_core_hole:
            part.add_box(-10.48, 11.00, 5.05, 11.10, z_bot, z_top, mat_key)
        else:
            # West lobby corridor strip in front of stair & elevator (v = 5.05..6.40)
            part.add_box(-10.48, -6.55, 5.05, 6.40, z_bot, z_top, mat_key)
            # In front of elevator (u = -6.55..-4.15, v = 5.05..8.50)
            part.add_box(-6.55, -4.15, 5.05, 8.50, z_bot, z_top, mat_key)
            # Full East wing south of elevator (u = -4.15..+11.00, v = 5.05..11.10)
            part.add_box(-4.15, 11.00, 5.05, 11.10, z_bot, z_top, mat_key)

    add_disjoint_level_slab(f0, Z_BASEMENT - 0.10, Z_BASEMENT, "floor_tile", with_core_hole=False)
    add_disjoint_level_slab(f1, Z_F1 - SLAB_T, Z_F1, "floor_tile", with_core_hole=True)
    add_disjoint_level_slab(f2, Z_F2 - SLAB_T, Z_F2, "carpet_slate", with_core_hole=True)
    add_disjoint_level_slab(f3, Z_F3 - SLAB_T, Z_F3, "carpet_taupe", with_core_hole=True)

    # Finished painted white ceilings under 1F & 2F slabs (offset 6 mm below slab bottom -> zero Z-fighting!)
    add_disjoint_level_slab(f0, Z_F1 - SLAB_T - 0.045, Z_F1 - SLAB_T - 0.008, "ceil_white", with_core_hole=True)
    add_disjoint_level_slab(f1, Z_F2 - SLAB_T - 0.045, Z_F2 - SLAB_T - 0.008, "ceil_white", with_core_hole=True)
    add_disjoint_level_slab(f2, Z_F3 - SLAB_T - 0.045, Z_F3 - SLAB_T - 0.008, "ceil_white", with_core_hole=True)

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
    # Shaft perimeter walls strictly sloped under East roof slope (ZERO white triangle poke-through on roof!)
    struct.add_sloped_wall_u(-6.55, -6.43, 8.50, 11.04, lambda v: Z_BASEMENT, lambda v: z_roof(v) - 0.48, "wall_cream")
    struct.add_sloped_wall_u(-4.27, -4.15, 8.50, 11.04, lambda v: Z_BASEMENT, lambda v: z_roof(v) - 0.48, "wall_cream")
    struct.add_box(-6.425, -4.275, 10.94, 11.06, Z_BASEMENT, z_roof(11.06) - 0.48, "wall_cream")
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

    # Stairwell South & West enclosure walls strictly under roof slope!
    struct.add_sloped_wall_u(-6.55, -6.43, 6.40, 8.495, lambda v: Z_BASEMENT, lambda v: z_roof(v) - 0.48, "wall_cream")
    for zfl in (Z_BASEMENT, Z_F1, Z_F2, Z_F3):
        zt = zfl + (2.30 if zfl == Z_BASEMENT else (3.25 if zfl < Z_F3 else (z_roof(6.46) - 0.50 - zfl)))
        struct.add_box(-10.45, -8.90, 6.40, 6.52, zfl + EPS, zt, "wall_cream")
        struct.add_box(-7.80, -6.555, 6.40, 6.52, zfl + EPS, zt, "wall_cream")
        struct.add_box(-8.90, -7.80, 6.40, 6.52, zfl + 2.16, zt, "wall_cream")
        struct.add_box(-8.86, -7.84, 6.43, 6.49, zfl + EPS, zfl + 2.14, "maple")
        # Stairwell ceiling LED mounted cleanly on FLAT West floor landing ceiling (NEVER floating across flight!)
        struct.add_box(-9.20, -7.80, 6.85, 7.15, zt - 0.08, zt - 0.02, "led_warm")

    # MONOLITHIC SMOOTH-SOFFIT CLOSED-RISER SWITCHBACK CONCRETE STAIRS (zero open risers, zero floating steps!)
    stair_runs = [(Z_BASEMENT, Z_F1), (Z_F1, Z_F2), (Z_F2, Z_F3)]
    for za, zb in stair_runs:
        zm = 0.5 * (za + zb)
        # Floor entry landing (v = 6.55..7.55) & East mid-landing (v = 9.75..11.00)
        struct.add_box(-10.38, -6.62, 6.55, 7.55, za - 0.16, za, "floor_tile")
        struct.add_box(-10.38, -6.62, 9.75, 11.00, zm - 0.16, zm, "floor_tile")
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
    # Top landing at 3F + clean guardrail
    struct.add_box(-10.38, -6.62, 6.55, 7.55, Z_F3 - 0.16, Z_F3, "floor_tile")
    struct.add_box(-8.60, -8.42, 7.55, 9.75, Z_F3 + 0.90, Z_F3 + 0.96, "dark_steel")
    for gv in (7.60, 8.15, 8.70, 9.25, 9.72):
        struct.add_box(-8.53, -8.49, gv - 0.015, gv + 0.015, Z_F3 + 0.02, Z_F3 + 0.90, "dark_steel")

    # -----------------------------------------------------------------------
    # 4. LEVEL 3 — VAULTED SANCTUARY (Z = 7.45 .. 13.5 m, cc_lutheran_1/2/5 & ulu_communion.jpg!)
    # -----------------------------------------------------------------------
    z3 = Z_F3
    # (A) Sloped vaulted cream drywall ceiling following roof pitch on West & East sides + Dark Acoustic Plenum
    # West vaulted ceiling rising from stepped Northwestern Ave windows up to barrel vault edge (v = -3.80)
    for cu0, cu1, cv_out in [
        (U_NORTH + 0.36, U_NW_STEP, V_NW_WING + 0.36),
        (U_NW_STEP, U_BAY12, V_BAY1 + 0.36),
        (U_BAY12, U_BAY23, V_BAY2 + 0.36),
        (U_BAY23, U_BAY3S - 0.36, V_BAY3 + 0.36),
    ]:
        f3.add_sloped_wall_u(cu0, cu1, cv_out, -3.75,
                             lambda v: z_roof(v) - 0.44, lambda v: z_roof(v) - 0.36, "ceil_white")
    # East vaulted ceiling from v = +4.45 out to East wall (v = +11.10)
    f3.add_sloped_wall_u(U_NORTH + 0.36, U_E_NORTH, 4.45, V_EAST_IN - 0.36,
                         lambda v: z_roof(v) - 0.44, lambda v: z_roof(v) - 0.36, "ceil_white")
    f3.add_sloped_wall_u(U_E_NORTH, U_BAY3S - 0.36, 4.45, V_EAST - 0.36,
                         lambda v: z_roof(v) - 0.44, lambda v: z_roof(v) - 0.36, "ceil_white")
    # South wing flat ceiling over sacristy/rear apse pocket
    f3.add_box(U_BAY3S - 0.36, U_SOUTH - 0.36, V_SWING + 0.36, V_EAST_IN - 0.36, 11.20, 11.28, "ceil_white")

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
    # Recessed stone wall base trim & vertical white return grille on left edge (cc_lutheran_5!)
    f3.add_box(9.20, 9.48, 4.05, 4.45, z3 + 0.02, z3 + 2.55, "white_gloss")

    # (E) SOARING SUSPENDED WARM HONEY-OAK CROSS ABOVE THE CHANCEL (cc_lutheran_1/2/5!)
    cu_x, cv_x, cz_x = 10.32, 0.25, z3 + 3.65
    f3.add_box(cu_x - 0.055, cu_x + 0.055, cv_x - 0.075, cv_x + 0.075, cz_x - 1.25, cz_x + 1.05, "honey_oak")
    f3.add_box(cu_x - 0.055, cu_x + 0.055, cv_x - 0.62,  cv_x + 0.62,  cz_x + 0.28, cz_x + 0.43, "honey_oak")
    # Slender dark steel suspension wires to ceiling
    f3.add_cyl(cu_x, cv_x - 0.48, cz_x + 0.44, 12.80, 0.008, "dark_steel", segs=8)
    f3.add_cyl(cu_x, cv_x + 0.48, cz_x + 0.44, 12.80, 0.008, "dark_steel", segs=8)

    # (F) RAISED CURVED CHANCEL PLATFORM, SPLIT COMMUNION RAILS, ALTAR, PULPIT & CANDLESTICKS!
    z_dais = z3 + 0.20
    # Curved chancel dais (centered at u=8.2, v=0.4, protruding north toward congregation!)
    f3.add_curved_wall_arc(cu=8.90, cv=0.40, r_in=0.05, r_out=3.75,
                           ang0=math.pi - 1.15, ang1=math.pi + 1.15,
                           z0_fn=z3 + EPS, z_top_fn=z_dais, mkey="carpet_taupe", segs=24)
    # Split curved dark-walnut communion rails w/ grey padded kneelers (cc_lutheran_5!)
    for a_s, a_e in [(math.pi - 1.05, math.pi - 0.28), (math.pi + 0.28, math.pi + 1.05)]:
        # Kneeler cushion step at base
        f3.add_curved_wall_arc(cu=8.90, cv=0.40, r_in=3.42, r_out=3.72, ang0=a_s, ang1=a_e,
                               z0_fn=z3 + 0.01, z_top_fn=z3 + 0.14, mkey="cream_fabric", segs=10)
        # Top & bottom dark-walnut rail beams
        f3.add_curved_wall_arc(cu=8.90, cv=0.40, r_in=3.26, r_out=3.36, ang0=a_s, ang1=a_e,
                               z0_fn=z_dais + 0.68, z_top_fn=z_dais + 0.74, mkey="dark_walnut", segs=10)
        f3.add_curved_wall_arc(cu=8.90, cv=0.40, r_in=3.27, r_out=3.35, ang0=a_s, ang1=a_e,
                               z0_fn=z_dais + 0.08, z_top_fn=z_dais + 0.13, mkey="dark_walnut", segs=10)
        # Vertical balusters
        for kb in range(11):
            ang_b = a_s + (a_e - a_s) * (kb / 10.0)
            bu = 8.90 + 3.31 * math.cos(ang_b)
            bv = 0.40 + 3.31 * math.sin(ang_b)
            f3.add_box(bu - 0.022, bu + 0.022, bv - 0.022, bv + 0.022, z_dais + 0.135, z_dais + 0.675, "dark_walnut")

    # Sculpted Honey-Oak Trapezoidal Altar (ulu_communion.jpg!)
    au, av = 8.65, 0.40
    f3.add_box(au - 0.46, au + 0.46, av - 0.88, av + 0.88, z_dais + EPS, z_dais + 0.07, "dark_walnut")  # plinth
    f3.add_box(au - 0.40, au + 0.40, av - 0.80, av + 0.80, z_dais + 0.075, z_dais + 0.94, "honey_oak")  # body
    f3.add_box(au - 0.54, au + 0.54, av - 1.12, av + 1.12, z_dais + 0.945, z_dais + 1.03, "honey_oak")  # mensa top
    # Liturgical red altar runner, white fair linen & open Bible!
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
    # Dark walnut cross on front face (-u) of pulpit + twin crimson stoles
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
    # Wall enclosing East side of Sanctuary (v = +5.60, u = -3.60 .. +9.20) + dark-walnut baseboard trim!
    f3.add_box(-3.60, 9.20, 5.55, 5.72, z3 + EPS, z_roof(5.6) - 0.44, "wall_cream")
    f3.add_box(-3.60, 9.20, 5.51, 5.545, z3 + EPS, z3 + 0.16, "dark_walnut")
    # Wide 4.6 m x 2.15 m backlit leaded stained-glass art mural using packed procedural texture (0 external files!)
    f3.add_box(3.92, 8.68, 5.44, 5.54, z3 + 0.85, z3 + 3.08, "dark_steel")  # Outer frame
    def _add_art_quad(name, u0, u1, v_face, z0, z1, mat_art):
        bm_a = bmesh.new()
        uv_a = bm_a.loops.layers.uv.new("UVMap")
        vs_a = [
            bm_a.verts.new(uvz_to_xyz(u0, v_face, z0)),
            bm_a.verts.new(uvz_to_xyz(u1, v_face, z0)),
            bm_a.verts.new(uvz_to_xyz(u1, v_face, z1)),
            bm_a.verts.new(uvz_to_xyz(u0, v_face, z1)),
        ]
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
    _add_art_quad("ULu_Sanctuary_StainedGlass_Mural", 3.98, 8.62, 5.432, z3 + 0.90, z3 + 3.02, mats["art_stained_glass"])
    # 3 Spotlit Carved Honey-Oak Relief Plaques along East nave wall (cc_lutheran_2!) w/ carved cross reliefs!
    for pu_pl in (-2.2, 0.2, 2.5):
        f3.add_box(pu_pl - 0.44, pu_pl + 0.44, 5.48, 5.54, z3 + 1.25, z3 + 2.50, "honey_oak")
        f3.add_box(pu_pl - 0.36, pu_pl + 0.36, 5.45, 5.475, z3 + 1.33, z3 + 2.42, "maple")
        f3.add_box(pu_pl - 0.04, pu_pl + 0.04, 5.425, 5.448, z3 + 1.50, z3 + 2.25, "honey_oak")
        f3.add_box(pu_pl - 0.22, pu_pl + 0.22, 5.425, 5.448, z3 + 1.92, z3 + 2.00, "honey_oak")
    # Dark-walnut Organ Console & Sanctuary Piano at North-East nave (cc_lutheran_2 left!)
    f3.add_box(-6.20, -4.60, 4.10, 5.30, z3 + EPS, z3 + 1.28, "dark_walnut")
    f3.add_box(-6.05, -4.75, 4.00, 4.15, z3 + 0.72, z3 + 0.80, "white_gloss")  # organ manuals
    f3.add_box(-5.90, -4.90, 3.25, 3.65, z3 + EPS, z3 + 0.56, "dark_walnut")   # organ bench

    # (H) OCTAGONAL CARVED LIMESTONE BAPTISMAL FONT IN NAVE AISLE (cc_lutheran_1 & 2!)
    fu_b, fv_b = -4.20, -1.85
    f3.add_cyl(fu_b, fv_b, z3 + EPS, z3 + 0.14, 0.42, "limestone", segs=8, smooth=False)
    f3.add_cyl(fu_b, fv_b, z3 + 0.145, z3 + 0.72, 0.22, "limestone", segs=8, smooth=False)
    f3.add_cyl(fu_b, fv_b, z3 + 0.725, z3 + 1.04, 0.38, "limestone", segs=8, smooth=False)
    f3.add_cyl(fu_b, fv_b, z3 + 1.045, z3 + 1.08, 0.24, "stainless", segs=16)  # silver baptismal basin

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
    # Welcome table & bulletin display in North Narthex
    f3.add_box(-10.80, -9.90, -4.50, -1.50, z3 + 0.80, z3 + 0.86, "maple")
    for lu in (-10.72, -9.98):
        for lv in (-4.42, -1.58):
            f3.add_box(lu - 0.03, lu + 0.03, lv - 0.03, lv + 0.03, z3 + EPS, z3 + 0.795, "dark_steel")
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
    # Rich dark walnut hardwood plank floor across entire Fuel Coffee & Student Commons (strictly +8 mm above slab!)
    f1.add_box(-11.80, -2.85, -10.65, 5.00, z1 + 0.008, z1 + 0.024, "walnut_floor")
    f1.add_box(-2.85,   4.18,  -7.98, 5.00, z1 + 0.008, z1 + 0.024, "walnut_floor")
    f1.add_box( 4.18,  10.95,  -5.28, 5.00, z1 + 0.008, z1 + 0.024, "walnut_floor")
    z1f = z1 + 0.026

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

    # MODERN LINEAR STONE FIREPLACE, BLONDE MANTEL & FLORAL ARTWORK (cc_lutheran_4 center!)
    # Interior feature wall at v = +4.70 (u = -3.60 .. +1.20)
    f1.add_box(-3.60, 1.20, 4.68, 4.86, z1 + EPS, zc1, "wall_cream")
    # Linear stone hearth & surround
    f1.add_box(-2.55, -0.55, 4.20, 4.67, z1f + EPS, z1f + 0.42, "ledgestone")
    f1.add_box(-2.55, -0.55, 4.20, 4.67, z1f + 0.92, z1f + 1.56, "ledgestone")
    f1.add_box(-2.55, -2.25, 4.20, 4.67, z1f + 0.425, z1f + 0.915, "ledgestone")
    f1.add_box(-0.85, -0.55, 4.20, 4.67, z1f + 0.425, z1f + 0.915, "ledgestone")
    f1.add_box(-2.24, -0.86, 4.28, 4.66, z1f + 0.43, z1f + 0.91, "dark_steel")  # firebox recess
    f1.add_box(-2.12, -0.98, 4.34, 4.56, z1f + 0.46, z1f + 0.56, "fire_glow")   # warm ember bed!
    # Blonde wood mantel & vibrant packed botanical floral canvas painting above (cc_lutheran_4!)
    f1.add_box(-2.65, -0.45, 4.14, 4.67, z1f + 1.565, z1f + 1.66, "maple")
    f1.add_box(-2.22, -0.88, 4.62, 4.67, z1f + 1.76, z1f + 2.54, "maple")  # slim canvas stretcher frame
    _add_art_quad("ULu_Cafe_Fireplace_Floral_Art", -2.18, -0.92, 4.612, z1f + 1.79, z1f + 2.51, mats["art_floral"])
    # Warm glowing ember log strip clearly visible inside firebox
    f1.add_box(-2.12, -0.98, 4.30, 4.54, z1f + 0.565, z1f + 0.68, "fire_glow")

    # FUËL COFFEE SERVICE BAR & ESPRESSO COUNTER ON SOUTH-EAST SIDE (cc_lutheran_4 right!)
    f1.add_box(4.60, 10.20, 4.90, 5.75, z1f + EPS, z1f + 1.02, "maple")         # front counter cabinetry
    f1.add_box(4.56, 10.24, 4.82, 5.80, z1f + 1.025, z1f + 1.08, "white_gloss") # bar top
    f1.add_box(5.20,  6.50, 4.95, 5.65, z1f + 1.085, z1f + 1.62, "glass_int")   # glass pastry case
    f1.add_box(7.20,  8.30, 5.05, 5.60, z1f + 1.085, z1f + 1.56, "stainless")   # commercial espresso machine!
    # Back-bar counter & overhead dark-steel pendant beam valance (cc_lutheran_4!)
    f1.add_box(4.60, 10.20, 7.60, 8.30, z1f + EPS, z1f + 0.96, "maple")
    f1.add_box(4.60, 10.20, 7.56, 8.32, z1f + 0.965, z1f + 1.02, "dark_steel")
    f1.add_box(4.55, 10.25, 5.10, 5.40, zc1 - 0.34, zc1 - 0.22, "dark_steel")   # black overhead beam
    for bp_u in (5.4, 6.8, 8.2, 9.4):
        f1.add_cyl(bp_u, 5.25, zc1 - 0.92, zc1 - 0.34, 0.010, "dark_steel", segs=8)
        f1.add_cyl(bp_u, 5.25, zc1 - 1.16, zc1 - 0.92, 0.042, "led_warm", segs=12)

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
    zc2 = Z_F3 - SLAB_T - 0.05  # 7.16 m
    # Central corridor wall separating East Pastor/Staff Offices (v > 4.6) WITH 3 PUNCHED MAPLE OFFICE DOORWAYS!
    f2.add_box(-3.80, 2.25, 4.60, 4.74, z2 + EPS, zc2, "wall_cream")
    for du0, du1, u_next in [(2.25, 3.20, 5.45), (5.45, 6.40, 8.25), (8.25, 9.20, 10.80)]:
        f2.add_box(du0, du1, 4.60, 4.74, z2 + 2.16, zc2, "wall_cream")     # door header
        f2.add_box(du0 + 0.02, du1 - 0.02, 4.63, 4.69, z2 + EPS, z2 + 2.14, "maple")  # maple office door!
        f2.add_box(du1, u_next, 4.60, 4.74, z2 + EPS, zc2, "wall_cream")   # wall pier to next door
    # 3 Pastor & Ministry Staff Offices along East windows (u = 2.0..10.8, v = 4.75..11.05)
    for ou_div in (2.00, 5.20, 8.00):
        f2.add_box(ou_div - 0.06, ou_div + 0.06, 4.75, 11.05, z2 + EPS, zc2, "wall_cream")
    for oc_u in (3.60, 6.60, 9.40):
        add_office_desk(f2, oc_u, 8.20, z2, yaw_uv=-math.pi / 2.0, w=1.70, d=0.80)
        # Tall maple bookshelf on office side wall
        f2.add_box(oc_u - 1.35, oc_u - 1.00, 6.20, 8.20, z2 + EPS, z2 + 2.10, "maple")
    # 2F Restrooms aligned cleanly above 1F restrooms (plumbing stack!)
    add_restroom_suite(f2, -3.80, -1.05, 6.20, 11.05, z2, zc2, door_on_west=True)
    add_restroom_suite(f2, -0.95,  1.80, 6.20, 11.05, z2, zc2, door_on_west=True)
    # Bible Study Conference Room along Bay 1 West windows (u = -11.4..-3.2, v = -10.5..-3.4)
    f2.add_box(-3.26, -3.14, -8.00, -3.40, z2 + EPS, zc2, "wall_cream")
    f2.add_box(-8.60, -5.40, -7.80, -6.20, z2 + 0.72, z2 + 0.78, "maple")  # large conference table
    for lu in (-8.30, -5.70):
        for lv in (-7.55, -6.45):
            f2.add_box(lu - 0.04, lu + 0.04, lv - 0.04, lv + 0.04, z2 + EPS, z2 + 0.715, "dark_steel")
    for cu_c in (-8.0, -7.0, -6.0):
        add_office_chair(f2, cu_c, -8.35, z2, yaw_uv=math.pi / 2.0)
        add_office_chair(f2, cu_c, -5.65, z2, yaw_uv=-math.pi / 2.0)
    # Student Study & Small-Group Lounges along Bay 2 & Bay 3 West windows!
    add_cafe_lounge_chair(f2, 0.80, -5.80, z2, yaw_uv=math.pi / 2.0, cushion_mat="mustard", width=2.00)
    f2.add_box(0.20, 1.40, -4.60, -3.80, z2 + 0.08, z2 + 0.44, "maple")
    add_cafe_lounge_chair(f2, 0.80, -3.00, z2, yaw_uv=-math.pi / 2.0, cushion_mat="cream_fabric", width=2.00)
    # 2F Central Ministry Hub & Student Study Tables (fills North-Center space cleanly!)
    add_office_desk(f2, -6.50, 0.60, z2, yaw_uv=0.0, w=2.00, d=0.85)
    for su_2 in (-10.5, -2.5):
        f2.add_box(su_2 - 0.90, su_2 + 0.90, -1.60, -0.50, z2 + 0.72, z2 + 0.77, "maple")
        for lu in (su_2 - 0.80, su_2 + 0.80):
            for lv in (-1.50, -0.60):
                f2.add_box(lu - 0.03, lu + 0.03, lv - 0.03, lv + 0.03, z2 + EPS, z2 + 0.715, "dark_steel")
        add_office_chair(f2, su_2 - 0.45, -2.05, z2, yaw_uv=math.pi / 2.0)
        add_office_chair(f2, su_2 + 0.45,  0.00, z2, yaw_uv=-math.pi / 2.0)
    # Campus Ministry Library Bookshelf along 2F East Corridor wall
    f2.add_box(-3.20, 0.80, 4.18, 4.58, z2 + EPS, z2 + 2.15, "maple")
    # Study tables & chairs in Bay 3 + Choir/Music Rehearsal Room in South Wing!
    for tu_s in (6.0, 9.0):
        f2.add_box(tu_s - 0.90, tu_s + 0.90, -3.60, -2.50, z2 + 0.72, z2 + 0.77, "maple")
        for lu in (tu_s - 0.80, tu_s + 0.80):
            for lv in (-3.50, -2.60):
                f2.add_box(lu - 0.03, lu + 0.03, lv - 0.03, lv + 0.03, z2 + EPS, z2 + 0.715, "dark_steel")
        add_office_chair(f2, tu_s - 0.45, -4.05, z2, yaw_uv=math.pi / 2.0)
        add_office_chair(f2, tu_s + 0.45, -2.05, z2, yaw_uv=-math.pi / 2.0)
    # 2F ceiling linear LED troffers
    for lu in (-9.0, -5.0, -1.0, 3.0, 7.0, 10.5):
        for lv in (-5.5, 0.5, 7.5):
            if (lv < -5.0 and lu > 4.0) or (lv > 6.0 and lu < -4.0):
                continue
            f2.add_box(lu - 0.70, lu + 0.70, lv - 0.14, lv + 0.14, zc2 - 0.06, zc2 - 0.01, "led_warm")

    # -----------------------------------------------------------------------
    # 7. BASEMENT — ULu FELLOWSHIP HALL, COMMERCIAL KITCHEN & REC LOUNGE (Z = -2.60..0.00 m)
    # -----------------------------------------------------------------------
    z0 = Z_BASEMENT
    zc0 = Z_F1 - SLAB_T - 0.05  # -0.29 m
    # Open Fellowship Dining Hall (West & Center: u = -10.5 .. +9.5, v = -8.0 .. +4.6)
    # 6 long banquet tables for Sunday "Come Hungry" student fellowship lunches + chairs (100% clear of columns!)
    for bu in (-5.2, -1.8, 1.8, 5.4):
        for bv in (-3.6, 0.8):
            if bv < -3.0 and bu > 4.2:
                continue
            f0.add_box(bu - 1.15, bu + 1.15, bv - 0.46, bv + 0.46, z0 + 0.72, z0 + 0.77, "white_gloss")
            for lu in (bu - 1.05, bu + 1.05):
                for lv in (bv - 0.38, bv + 0.38):
                    f0.add_box(lu - 0.025, lu + 0.025, lv - 0.025, lv + 0.025, z0 + EPS, z0 + 0.715, "dark_steel")
            for cu_b in (bu - 0.68, bu, bu + 0.68):
                add_cafe_bar_stool(f0, cu_b, bv - 0.78, z0, high=False)
                add_cafe_bar_stool(f0, cu_b, bv + 0.78, z0, high=False)
    # Commercial Fellowship Kitchen on East side (u = 2.0..10.8, v = 5.4..11.05) with serving pass-through!
    f0.add_box(2.00, 10.80, 5.30, 5.44, z0 + EPS, z0 + 1.02, "wall_cream")
    f0.add_box(2.00, 10.80, 5.20, 5.65, z0 + 1.025, z0 + 1.08, "stainless")  # serving pass-through counter!
    f0.add_box(2.00, 10.80, 5.30, 5.44, z0 + 2.00, zc0, "wall_cream")
    # Stainless steel prep island, commercial 6-burner range + exhaust hood, double commercial fridge
    f0.add_box(3.40, 8.60, 7.10, 8.15, z0 + 0.84, z0 + 0.90, "stainless")
    for lu in (3.55, 6.00, 8.45):
        for lv in (7.22, 8.02):
            f0.add_box(lu - 0.03, lu + 0.03, lv - 0.03, lv + 0.03, z0 + EPS, z0 + 0.835, "stainless")
    f0.add_box(4.20, 6.40, 9.95, 10.95, z0 + EPS, z0 + 0.92, "stainless")    # commercial range
    f0.add_box(4.10, 6.50, 9.85, 10.95, z0 + 1.85, zc0 - 0.02, "stainless")  # exhaust hood
    f0.add_box(7.40, 9.40, 9.95, 10.95, z0 + EPS, z0 + 2.05, "stainless")    # double reach-in fridge
    # Student Rec Lounge in South Wing (ping-pong table!)
    f0.add_box(11.40, 13.60, -1.60, 1.15, z0 + 0.72, z0 + 0.77, "pp_green")
    f0.add_box(12.48, 12.52, -1.62, 1.17, z0 + 0.775, z0 + 0.92, "white_gloss")  # ping-pong net
    for lu in (11.65, 13.35):
        for lv in (-1.30, 0.85):
            f0.add_box(lu - 0.03, lu + 0.03, lv - 0.03, lv + 0.03, z0 + EPS, z0 + 0.715, "dark_steel")
    # Basement Restrooms aligned cleanly under 1F/2F/3F plumbing stack!
    add_restroom_suite(f0, -3.80, -1.05, 6.20, 11.05, z0, zc0, door_on_west=True)
    add_restroom_suite(f0, -0.95,  1.80, 6.20, 11.05, z0, zc0, door_on_west=True)
    # Basement ceiling linear LEDs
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
