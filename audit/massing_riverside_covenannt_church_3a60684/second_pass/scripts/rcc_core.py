"""Core coordinates, constants, procedural PBR materials, and geometry helpers
for Riverside Covenant Church (massing_riverside_covenannt_church_3a60684)."""

import math
import os
import bpy
import bmesh
from mathutils import Matrix, Vector

BUILDING_ID = "massing_riverside_covenannt_church_3a60684"
SCENE_NAME = f"Building_{BUILDING_ID}"
COLL_NAME = f"Asset_{BUILDING_ID}"
TEX_DIR = r"C:\Users\Tobin\Documents\Blender\PurdueMap\audit\massing_riverside_covenannt_church_3a60684\second_pass\textures"

# Verified Purdue GIS footprint & local orthogonal frame
CX, CY = -140.7135, 2007.4338
UX, UY = 0.9999281095970652, -0.01199064792409442
VX, VY = 0.01199064792409442, 0.9999281095970652
HALF_U = 16.2084  # 32.4168 m East-West
HALF_V = 6.6629   # 13.3258 m North-South

# Exact vertical architectural elevations (2018 3DEP LiDAR + GSV 01..08)
Z_GROUND = 0.00
Z_LOW_FLR = 0.06
Z_LOW_CEIL = 2.40
Z_MAIN_FLR = 2.52
Z_PORCH = 1.50
Z_EAVE = 4.82
Z_RIDGE = 7.40
ROOF_SLOPE = (Z_RIDGE - Z_EAVE) / HALF_V  # 0.387219
WALL_T = 0.30
IN_U = HALF_U - WALL_T  # 15.9084
IN_V = HALF_V - WALL_T  # 6.3629

# 5 evenly spaced recessed vertical bi-level window bays on North & South walls
BAY_US = (-9.60, -4.75, 0.10, 4.95, 9.80)
BAY_W = 1.12
LOW_WIN_Z0, LOW_WIN_Z1 = 0.30, 1.18
UP_WIN_Z0, UP_WIN_Z1 = 2.86, 4.42

# Global registries used by builder & audit
MATS = {}
GLAZING_RECORDS = []


def uvz_to_world(u, v, z):
    return Vector((CX + u * UX + v * VX, CY + u * UY + v * VY, z))


def local_frame_matrix(u, v, z, yaw_local=0.0):
    th = math.atan2(UY, UX) + yaw_local
    c, s = math.cos(th), math.sin(th)
    p = uvz_to_world(u, v, z)
    return Matrix((
        (c, -s, 0.0, p.x),
        (s, c, 0.0, p.y),
        (0.0, 0.0, 1.0, p.z),
        (0.0, 0.0, 0.0, 1.0),
    ))


def roof_z(v):
    return Z_RIDGE - abs(v) * ROOF_SLOPE


def vault_z(v):
    return (Z_RIDGE - 0.34) - abs(v) * ROOF_SLOPE


def link_obj(obj, coll):
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    coll.objects.link(obj)
    return obj


def set_flat_uvs(bm, scale=1.0):
    uv_layer = bm.loops.layers.uv.verify()
    for f in bm.faces:
        n = f.normal
        ax, ay, az = abs(n.x), abs(n.y), abs(n.z)
        for loop in f.loops:
            co = loop.vert.co
            if az >= ax and az >= ay:
                u, v = co.x * scale, co.y * scale
            elif ax >= ay:
                u, v = co.y * scale, co.z * scale
            else:
                u, v = co.x * scale, co.z * scale
            loop[uv_layer].uv = (u, v)


def make_box(coll, name, u0, u1, v0, v1, z0, z1, mat, uv_scale=1.0, bevel=0.0):
    if u1 <= u0 + 1e-5 or v1 <= v0 + 1e-5 or z1 <= z0 + 1e-5:
        return None
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    pts = [
        uvz_to_world(u0, v0, z0), uvz_to_world(u1, v0, z0),
        uvz_to_world(u1, v1, z0), uvz_to_world(u0, v1, z0),
        uvz_to_world(u0, v0, z1), uvz_to_world(u1, v0, z1),
        uvz_to_world(u1, v1, z1), uvz_to_world(u0, v1, z1),
    ]
    vs = [bm.verts.new(p) for p in pts]
    faces = [
        (0, 3, 2, 1), (4, 5, 6, 7),
        (0, 1, 5, 4), (2, 3, 7, 6),
        (1, 2, 6, 5), (3, 0, 4, 7),
    ]
    for f in faces:
        bm.faces.new([vs[i] for i in f])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if bevel > 0.0:
        bmesh.ops.bevel(bm, geom=list(bm.edges), offset=bevel, segments=2, affect='EDGES', clamp_overlap=True)
    set_flat_uvs(bm, uv_scale)
    bm.to_mesh(me)
    bm.free()
    obj = bpy.data.objects.new(name, me)
    if mat:
        obj.data.materials.append(mat)
    return link_obj(obj, coll)


def make_prism(coll, name, pts_uv, z0, z1, mat, uv_scale=1.0):
    """Extrude CCW 2D polygon in local (u, v) from z0 to z1."""
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    n = len(pts_uv)
    bot = [bm.verts.new(uvz_to_world(u, v, z0)) for (u, v) in pts_uv]
    top = [bm.verts.new(uvz_to_world(u, v, z1)) for (u, v) in pts_uv]
    bm.faces.new(list(reversed(bot)))
    bm.faces.new(top)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new([bot[i], bot[j], top[j], top[i]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    set_flat_uvs(bm, uv_scale)
    bm.to_mesh(me)
    bm.free()
    obj = bpy.data.objects.new(name, me)
    if mat:
        obj.data.materials.append(mat)
    return link_obj(obj, coll)


def make_quad_extrude_u(coll, name, u0, u1, pts_vz, mat, uv_scale=1.0):
    """Extrude 2D polygon in (v, z) along u from u0 to u1."""
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    n = len(pts_vz)
    w0 = [bm.verts.new(uvz_to_world(u0, v, z)) for (v, z) in pts_vz]
    w1 = [bm.verts.new(uvz_to_world(u1, v, z)) for (v, z) in pts_vz]
    bm.faces.new(list(reversed(w0)))
    bm.faces.new(w1)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new([w0[i], w0[j], w1[j], w1[i]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    set_flat_uvs(bm, uv_scale)
    bm.to_mesh(me)
    bm.free()
    obj = bpy.data.objects.new(name, me)
    if mat:
        obj.data.materials.append(mat)
    return link_obj(obj, coll)


def make_quad_extrude_v(coll, name, v0, v1, pts_uz, mat, uv_scale=1.0):
    """Extrude 2D polygon in (u, z) along v from v0 to v1."""
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    n = len(pts_uz)
    s0 = [bm.verts.new(uvz_to_world(u, v0, z)) for (u, z) in pts_uz]
    s1 = [bm.verts.new(uvz_to_world(u, v1, z)) for (u, z) in pts_uz]
    bm.faces.new(list(reversed(s0)))
    bm.faces.new(s1)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new([s0[i], s0[j], s1[j], s1[i]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    set_flat_uvs(bm, uv_scale)
    bm.to_mesh(me)
    bm.free()
    obj = bpy.data.objects.new(name, me)
    if mat:
        obj.data.materials.append(mat)
    return link_obj(obj, coll)


def make_cyl(coll, name, u, v, z0, z1, r0, r1=None, segs=16, mat=None):
    if r1 is None:
        r1 = r0
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bot, top = [], []
    for i in range(segs):
        a = 2.0 * math.pi * i / segs
        ca, sa = math.cos(a), math.sin(a)
        bot.append(bm.verts.new(uvz_to_world(u + r0 * ca, v + r0 * sa, z0)))
        top.append(bm.verts.new(uvz_to_world(u + r1 * ca, v + r1 * sa, z1)))
    bm.faces.new(list(reversed(bot)))
    bm.faces.new(top)
    for i in range(segs):
        j = (i + 1) % segs
        bm.faces.new([bot[i], bot[j], top[j], top[i]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    set_flat_uvs(bm, 1.0)
    bm.to_mesh(me)
    bm.free()
    obj = bpy.data.objects.new(name, me)
    for p in obj.data.polygons:
        p.use_smooth = True
    if mat:
        obj.data.materials.append(mat)
    return link_obj(obj, coll)


def make_tube(coll, name, p0_uvz, p1_uvz, r, segs=10, mat=None):
    """Smooth cylinder connecting two local (u, v, z) endpoints."""
    w0 = uvz_to_world(*p0_uvz)
    w1 = uvz_to_world(*p1_uvz)
    dv = w1 - w0
    length = dv.length
    if length < 1e-5:
        return None
    z_axis = dv.normalized()
    ref = Vector((0, 0, 1)) if abs(z_axis.z) < 0.95 else Vector((1, 0, 0))
    x_axis = ref.cross(z_axis).normalized()
    y_axis = z_axis.cross(x_axis).normalized()
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    v0s, v1s = [], []
    for i in range(segs):
        a = 2.0 * math.pi * i / segs
        off = (x_axis * math.cos(a) + y_axis * math.sin(a)) * r
        v0s.append(bm.verts.new(w0 + off))
        v1s.append(bm.verts.new(w1 + off))
    bm.faces.new(list(reversed(v0s)))
    bm.faces.new(v1s)
    for i in range(segs):
        j = (i + 1) % segs
        bm.faces.new([v0s[i], v0s[j], v1s[j], v1s[i]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    obj = bpy.data.objects.new(name, me)
    for p in obj.data.polygons:
        p.use_smooth = True
    if mat:
        obj.data.materials.append(mat)
    return link_obj(obj, coll)


def make_textured_panel(coll, name, p_bl, p_br, p_tr, p_tl, mat):
    """Single crisp UV-mapped front-facing quad panel from 4 local (u, v, z) corners."""
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    vs = [bm.verts.new(uvz_to_world(*p)) for p in (p_bl, p_br, p_tr, p_tl)]
    f = bm.faces.new(vs)
    uv_layer = bm.loops.layers.uv.verify()
    uvs = [(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)]
    for loop, uv in zip(f.loops, uvs):
        loop[uv_layer].uv = uv
    bm.to_mesh(me)
    bm.free()
    obj = bpy.data.objects.new(name, me)
    obj.data.materials.append(mat)
    return link_obj(obj, coll)


def make_glazing_pane(coll, name, p_bl, p_br, p_tr, p_tl, mat, out_dir_uv, frosted=False):
    """Single-sheet architectural glazing with outward-facing normal + audit registration."""
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    vs = [bm.verts.new(uvz_to_world(*p)) for p in (p_bl, p_br, p_tr, p_tl)]
    f = bm.faces.new(vs)
    out_w = Vector((out_dir_uv[0] * UX + out_dir_uv[1] * VX,
                    out_dir_uv[0] * UY + out_dir_uv[1] * VY, 0.0)).normalized()
    f.normal_update()
    if f.normal.dot(out_w) < 0:
        f.normal_flip()
    bm.to_mesh(me)
    bm.free()
    obj = bpy.data.objects.new(name, me)
    obj.data.materials.append(mat)
    link_obj(obj, coll)
    center = (Vector(p_bl) + Vector(p_br) + Vector(p_tr) + Vector(p_tl)) * 0.25
    GLAZING_RECORDS.append({
        "name": name,
        "center_uvz": (center.x, center.y, center.z),
        "out_uv": out_dir_uv,
        "frosted": frosted,
    })
    return obj


def add_area_light(coll, name, u, v, z, sx, sy, energy, color=(1.0, 0.94, 0.84), rot_x=0.0, rot_y=0.0):
    """Native Cycles invisible area light (camera=False, shadow/diffuse/glossy clean)."""
    ld = bpy.data.lights.new(name, type='AREA')
    ld.shape = 'RECTANGLE'
    ld.size = sx
    ld.size_y = sy
    ld.energy = energy
    ld.color = color
    obj = bpy.data.objects.new(name, ld)
    obj.matrix_world = local_frame_matrix(u, v, z) @ Matrix.Rotation(rot_x, 4, 'X') @ Matrix.Rotation(rot_y, 4, 'Y')
    obj.visible_camera = False
    obj.visible_glossy = False
    obj.visible_transmission = False
    return link_obj(obj, coll)


def _simple_mat(name, color, rough=0.5, metal=0.0, coat=0.0, emission=0.0, em_color=None):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metal
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = coat
    if emission > 0.0:
        bsdf.inputs["Emission Color"].default_value = (*(em_color or color), 1.0)
        bsdf.inputs["Emission Strength"].default_value = emission
    return m


def _img_mat(name, filename, rough=0.45, emission=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    tex = nt.nodes.new("ShaderNodeTexImage")
    path = os.path.join(TEX_DIR, filename)
    img = bpy.data.images.load(path, check_existing=True)
    img.pack()
    tex.image = img
    bsdf.inputs["Roughness"].default_value = rough
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    if emission > 0.0:
        nt.links.new(tex.outputs["Color"], bsdf.inputs["Emission Color"])
        bsdf.inputs["Emission Strength"].default_value = emission
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def _procedural_brick_mat():
    """Variegated Mid-Century clinker red-brown/charcoal running-bond brick (gsv_01..08)."""
    m = bpy.data.materials.new("Mat_RCC_Brick")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    brk = nt.nodes.new("ShaderNodeTexBrick")
    brk.offset = 0.5
    brk.inputs["Scale"].default_value = 3.8
    brk.inputs["Brick Width"].default_value = 0.72
    brk.inputs["Row Height"].default_value = 0.24
    brk.inputs["Mortar Size"].default_value = 0.024
    brk.inputs["Mortar Smooth"].default_value = 0.15
    brk.inputs["Bias"].default_value = -0.10
    brk.inputs["Color1"].default_value = (0.22, 0.068, 0.042, 1.0)
    brk.inputs["Color2"].default_value = (0.075, 0.038, 0.032, 1.0)
    brk.inputs["Mortar"].default_value = (0.30, 0.28, 0.25, 1.0)
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 6.5
    noise.inputs["Detail"].default_value = 6.0
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = 'RGBA'
    mix.blend_type = 'MULTIPLY'
    mix.inputs["Factor"].default_value = 0.32
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.32
    bump.inputs["Distance"].default_value = 0.014
    nt.links.new(tc.outputs["UV"], brk.inputs["Vector"])
    nt.links.new(tc.outputs["Object"], noise.inputs["Vector"])
    nt.links.new(brk.outputs["Color"], mix.inputs["A"])
    nt.links.new(noise.outputs["Color"], mix.inputs["B"])
    nt.links.new(mix.outputs["Result"], bsdf.inputs["Base Color"])
    nt.links.new(brk.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    bsdf.inputs["Roughness"].default_value = 0.84
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def _procedural_shingle_mat():
    """Warm weathered medium-brown architectural asphalt shingles (gsv_01..08)."""
    m = bpy.data.materials.new("Mat_RCC_Shingle")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    brk = nt.nodes.new("ShaderNodeTexBrick")
    brk.inputs["Scale"].default_value = 2.9
    brk.inputs["Brick Width"].default_value = 0.92
    brk.inputs["Row Height"].default_value = 0.34
    brk.inputs["Mortar Size"].default_value = 0.018
    brk.inputs["Color1"].default_value = (0.115, 0.072, 0.048, 1.0)
    brk.inputs["Color2"].default_value = (0.062, 0.040, 0.028, 1.0)
    brk.inputs["Mortar"].default_value = (0.030, 0.022, 0.018, 1.0)
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 18.0
    noise.inputs["Detail"].default_value = 8.0
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.36
    bump.inputs["Distance"].default_value = 0.015
    nt.links.new(tc.outputs["UV"], brk.inputs["Vector"])
    nt.links.new(tc.outputs["Object"], noise.inputs["Vector"])
    nt.links.new(brk.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(brk.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    bsdf.inputs["Roughness"].default_value = 0.94
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.14
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def _procedural_tile_mat(name, color=(0.91, 0.92, 0.90), mortar=(0.66, 0.68, 0.67), scale=6.0):
    """True-scale crisp subway ceramic tile (works cleanly on all 4 walls)."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    brk = nt.nodes.new("ShaderNodeTexBrick")
    brk.offset = 0.5
    brk.inputs["Scale"].default_value = scale
    brk.inputs["Brick Width"].default_value = 0.85
    brk.inputs["Row Height"].default_value = 0.34
    brk.inputs["Mortar Size"].default_value = 0.022
    brk.inputs["Color1"].default_value = (*color, 1.0)
    brk.inputs["Color2"].default_value = (color[0] * 0.97, color[1] * 0.98, color[2] * 0.99, 1.0)
    brk.inputs["Mortar"].default_value = (*mortar, 1.0)
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.16
    bump.inputs["Distance"].default_value = 0.006
    nt.links.new(tc.outputs["UV"], brk.inputs["Vector"])
    nt.links.new(brk.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(brk.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    bsdf.inputs["Roughness"].default_value = 0.18
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def _clear_glass_mat():
    """Single-sheet architectural glazing using Backfacing -> Transparent."""
    m = bpy.data.materials.new("Mat_RCC_ClearGlass")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    lp = nt.nodes.new("ShaderNodeLightPath")
    trans = nt.nodes.new("ShaderNodeBsdfTransparent")
    trans.inputs["Color"].default_value = (0.94, 0.97, 0.98, 1.0)
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (0.78, 0.88, 0.92, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.04
    bsdf.inputs["IOR"].default_value = 1.48
    bsdf.inputs["Transmission Weight"].default_value = 0.82
    bsdf.inputs["Alpha"].default_value = 0.32
    m_sh = nt.nodes.new("ShaderNodeMixShader")
    m_bf = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(lp.outputs["Is Shadow Ray"], m_sh.inputs["Fac"])
    nt.links.new(bsdf.outputs["BSDF"], m_sh.inputs[1])
    nt.links.new(trans.outputs["BSDF"], m_sh.inputs[2])
    nt.links.new(geo.outputs["Backfacing"], m_bf.inputs["Fac"])
    nt.links.new(m_sh.outputs["Shader"], m_bf.inputs[1])
    nt.links.new(trans.outputs["BSDF"], m_bf.inputs[2])
    nt.links.new(m_bf.outputs["Shader"], out.inputs["Surface"])
    return m


def _frosted_privacy_glass_mat():
    """Double-sided milky frosted privacy glass for restrooms (never Backfacing->Transparent)."""
    m = bpy.data.materials.new("Mat_RCC_FrostedGlass")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    lp = nt.nodes.new("ShaderNodeLightPath")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (0.88, 0.92, 0.93, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.55
    bsdf.inputs["Transmission Weight"].default_value = 0.28
    transl = nt.nodes.new("ShaderNodeBsdfTranslucent")
    transl.inputs["Color"].default_value = (0.86, 0.91, 0.92, 1.0)
    trans = nt.nodes.new("ShaderNodeBsdfTransparent")
    trans.inputs["Color"].default_value = (0.82, 0.86, 0.88, 1.0)
    mix1 = nt.nodes.new("ShaderNodeMixShader")
    mix1.inputs["Fac"].default_value = 0.45
    mix2 = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(bsdf.outputs["BSDF"], mix1.inputs[1])
    nt.links.new(transl.outputs["BSDF"], mix1.inputs[2])
    nt.links.new(lp.outputs["Is Shadow Ray"], mix2.inputs["Fac"])
    nt.links.new(mix1.outputs["Shader"], mix2.inputs[1])
    nt.links.new(trans.outputs["BSDF"], mix2.inputs[2])
    nt.links.new(mix2.outputs["Shader"], out.inputs["Surface"])
    return m


def build_materials():
    MATS.clear()
    MATS["brick"] = _procedural_brick_mat()
    MATS["shingle"] = _procedural_shingle_mat()
    MATS["clear_glass"] = _clear_glass_mat()
    MATS["frosted_glass"] = _frosted_privacy_glass_mat()
    MATS["subway_tile"] = _procedural_tile_mat("Mat_RCC_SubwayTile")
    MATS["floor_tile"] = _procedural_tile_mat("Mat_RCC_FloorTile", (0.74, 0.72, 0.68), (0.50, 0.48, 0.45), scale=3.2)

    # Exterior palette (calibrated for AgX photorealism matching gsv_01..08)
    MATS["sage_olive"] = _simple_mat("Mat_RCC_SageOlive", (0.165, 0.180, 0.130), rough=0.74)
    MATS["sage_olive_dark"] = _simple_mat("Mat_RCC_SageOliveDark", (0.105, 0.118, 0.085), rough=0.70)
    MATS["dark_trim"] = _simple_mat("Mat_RCC_DarkTrim", (0.065, 0.048, 0.038), rough=0.58)
    MATS["white_trim"] = _simple_mat("Mat_RCC_WhiteTrim", (0.86, 0.86, 0.84), rough=0.40)
    MATS["limestone"] = _simple_mat("Mat_RCC_Limestone", (0.56, 0.53, 0.47), rough=0.84)
    MATS["concrete"] = _simple_mat("Mat_RCC_Concrete", (0.45, 0.44, 0.42), rough=0.88)
    MATS["asphalt"] = _simple_mat("Mat_RCC_Asphalt", (0.085, 0.088, 0.094), rough=0.92)
    MATS["paint_stripe"] = _simple_mat("Mat_RCC_Stripe", (0.88, 0.88, 0.86), rough=0.62)
    MATS["gravel"] = _simple_mat("Mat_RCC_Gravel", (0.34, 0.32, 0.30), rough=0.95)
    MATS["grass"] = _simple_mat("Mat_RCC_Grass", (0.078, 0.185, 0.048), rough=0.90)
    MATS["mulch"] = _simple_mat("Mat_RCC_Mulch", (0.085, 0.055, 0.035), rough=0.94)
    MATS["bark"] = _simple_mat("Mat_RCC_Bark", (0.11, 0.075, 0.052), rough=0.92)
    MATS["leaf_1"] = _simple_mat("Mat_RCC_Leaf1", (0.055, 0.150, 0.038), rough=0.68)
    MATS["leaf_2"] = _simple_mat("Mat_RCC_Leaf2", (0.088, 0.215, 0.052), rough=0.65)
    MATS["leaf_3"] = _simple_mat("Mat_RCC_Leaf3", (0.135, 0.265, 0.068), rough=0.62)
    MATS["pine_needle"] = _simple_mat("Mat_RCC_Pine", (0.038, 0.105, 0.042), rough=0.72)
    MATS["flower_yellow"] = _simple_mat("Mat_RCC_Daffodil", (0.85, 0.68, 0.08), rough=0.55)
    MATS["wrought_iron"] = _simple_mat("Mat_RCC_WroughtIron", (0.04, 0.04, 0.045), rough=0.38, metal=0.88)
    MATS["flue_clay"] = _simple_mat("Mat_RCC_FlueClay", (0.34, 0.14, 0.08), rough=0.84)
    MATS["sconce_glow"] = _simple_mat("Mat_RCC_SconceGlow", (0.98, 0.95, 0.86), rough=0.28, emission=1.8, em_color=(1.0, 0.93, 0.78))

    # Interior architectural finishes (calibrated rich walnut/oak/burgundy under AgX)
    MATS["wall_cream"] = _simple_mat("Mat_RCC_WallCream", (0.84, 0.81, 0.74), rough=0.78)
    MATS["wall_sage"] = _simple_mat("Mat_RCC_WallSage", (0.64, 0.70, 0.63), rough=0.78)
    MATS["wall_nursery"] = _simple_mat("Mat_RCC_WallNursery", (0.78, 0.84, 0.88), rough=0.76)
    MATS["ceil_white"] = _simple_mat("Mat_RCC_CeilWhite", (0.90, 0.89, 0.87), rough=0.86)
    MATS["oak"] = _simple_mat("Mat_RCC_Oak", (0.28, 0.155, 0.068), rough=0.42, coat=0.15)
    MATS["oak_dark"] = _simple_mat("Mat_RCC_OakDark", (0.14, 0.075, 0.032), rough=0.38, coat=0.18)
    MATS["glulam"] = _simple_mat("Mat_RCC_Glulam", (0.20, 0.105, 0.045), rough=0.50)
    MATS["wood_deck"] = _simple_mat("Mat_RCC_WoodDeck", (0.36, 0.215, 0.098), rough=0.56)
    MATS["floor_oak"] = _simple_mat("Mat_RCC_FloorOak", (0.34, 0.205, 0.095), rough=0.38, coat=0.12)
    MATS["floor_slate"] = _simple_mat("Mat_RCC_FloorSlate", (0.20, 0.22, 0.24), rough=0.58)
    MATS["carpet_neutral"] = _simple_mat("Mat_RCC_CarpetNeutral", (0.34, 0.31, 0.28), rough=0.92)
    MATS["carpet_burgundy"] = _simple_mat("Mat_RCC_CarpetBurgundy", (0.16, 0.018, 0.022), rough=0.90)
    MATS["pew_cushion"] = _simple_mat("Mat_RCC_PewCushion", (0.18, 0.020, 0.024), rough=0.84)
    MATS["chair_blue"] = _simple_mat("Mat_RCC_ChairBlue", (0.09, 0.18, 0.32), rough=0.82)
    MATS["chair_sage"] = _simple_mat("Mat_RCC_ChairSage", (0.16, 0.26, 0.20), rough=0.82)
    MATS["linen_cream"] = _simple_mat("Mat_RCC_LinenCream", (0.85, 0.81, 0.74), rough=0.86)
    MATS["brass"] = _simple_mat("Mat_RCC_Brass", (0.72, 0.54, 0.18), rough=0.26, metal=0.92)
    MATS["steel"] = _simple_mat("Mat_RCC_Steel", (0.54, 0.57, 0.60), rough=0.24, metal=0.94)
    MATS["chrome"] = _simple_mat("Mat_RCC_Chrome", (0.84, 0.86, 0.88), rough=0.12, metal=0.96)
    MATS["porcelain"] = _simple_mat("Mat_RCC_Porcelain", (0.94, 0.95, 0.96), rough=0.12, coat=0.35)
    MATS["mirror"] = _simple_mat("Mat_RCC_Mirror", (0.92, 0.94, 0.96), rough=0.03, metal=0.98)
    MATS["counter_granite"] = _simple_mat("Mat_RCC_CounterGranite", (0.18, 0.19, 0.20), rough=0.22, coat=0.28)
    MATS["ebony"] = _simple_mat("Mat_RCC_Ebony", (0.03, 0.03, 0.035), rough=0.14, coat=0.45)
    MATS["ivory"] = _simple_mat("Mat_RCC_Ivory", (0.92, 0.90, 0.84), rough=0.28)
    MATS["partition_tan"] = _simple_mat("Mat_RCC_StallTan", (0.50, 0.46, 0.40), rough=0.46)
    MATS["lamp_opal"] = _simple_mat("Mat_RCC_LampOpal", (0.99, 0.95, 0.84), rough=0.25, emission=2.2, em_color=(1.0, 0.92, 0.75))
    MATS["cross_glow"] = _simple_mat("Mat_RCC_CrossGlow", (1.0, 0.90, 0.68), rough=0.4, emission=3.5, em_color=(1.0, 0.88, 0.62))
    MATS["rug_play"] = _simple_mat("Mat_RCC_PlayRug", (0.14, 0.34, 0.48), rough=0.90)
    MATS["book_red"] = _simple_mat("Mat_RCC_BookRed", (0.36, 0.06, 0.06), rough=0.74)
    MATS["book_blue"] = _simple_mat("Mat_RCC_BookBlue", (0.07, 0.14, 0.34), rough=0.74)
    MATS["book_green"] = _simple_mat("Mat_RCC_BookGreen", (0.08, 0.26, 0.12), rough=0.74)
    MATS["book_gold"] = _simple_mat("Mat_RCC_BookGold", (0.56, 0.40, 0.09), rough=0.70)

    # All 17 crisp packed RGBA textures
    MATS["tex_wall_sign"] = _img_mat("Mat_Tex_WallSign", "ext_riverside_wall_sign.png", rough=0.35)
    MATS["tex_ramp_sign"] = _img_mat("Mat_Tex_RampSign", "ext_ramp_access_sign.png", rough=0.35)
    MATS["tex_ada_sign"] = _img_mat("Mat_Tex_AdaSign", "ext_ada_parking_sign.png", rough=0.35)
    MATS["tex_cornerstone"] = _img_mat("Mat_Tex_Cornerstone", "ext_cornerstone_plaque.png", rough=0.78)
    MATS["tex_sanctuary_screen"] = _img_mat("Mat_Tex_SanctuaryScreen", "int_sanctuary_screen.png", rough=0.30, emission=0.85)
    MATS["tex_ministries"] = _img_mat("Mat_Tex_Ministries", "int_ministries_board.png", rough=0.55)
    MATS["tex_hymnal"] = _img_mat("Mat_Tex_Hymnal", "int_hymnal_sheet.png", rough=0.72)
    MATS["tex_banner"] = _img_mat("Mat_Tex_Banner", "int_liturgical_banner.png", rough=0.80)
    MATS["tex_fellowship"] = _img_mat("Mat_Tex_Fellowship", "int_fellowship_banner.png", rough=0.70)
    MATS["tex_kitchen"] = _img_mat("Mat_Tex_Kitchen", "int_kitchen_checklist.png", rough=0.45)
    MATS["tex_whiteboard"] = _img_mat("Mat_Tex_Whiteboard", "int_classroom_whiteboard.png", rough=0.22)
    MATS["tex_nursery"] = _img_mat("Mat_Tex_Nursery", "int_nursery_mural.png", rough=0.68)
    MATS["tex_diploma"] = _img_mat("Mat_Tex_Diploma", "int_pastor_diploma.png", rough=0.35)
    MATS["tex_laptop"] = _img_mat("Mat_Tex_Laptop", "int_laptop_screen.png", rough=0.20, emission=0.75)
    MATS["tex_av_mon"] = _img_mat("Mat_Tex_AvMonitor", "int_av_monitor.png", rough=0.20, emission=0.80)
    MATS["tex_exit"] = _img_mat("Mat_Tex_Exit", "int_exit_sign.png", rough=0.28, emission=1.10)
    MATS["tex_painting"] = _img_mat("Mat_Tex_Painting", "int_wabash_painting.png", rough=0.48)
    return MATS
