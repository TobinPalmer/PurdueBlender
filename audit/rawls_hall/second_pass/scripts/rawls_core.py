"""Core local-frame transform, constants, AgX-calibrated PBR shaders, and clean
geometry/mesh-merging helpers for Jerry S. Rawls Hall (rawls_hall, RAWL)."""

import math
import os
import bpy
import bmesh
from mathutils import Matrix, Vector

BUILDING_ID = "rawls_hall"
SCENE_NAME = "Building_rawls_hall"
COLL_NAME = "Asset_rawls_hall"
ROOT_NAME = "AssetRoot_rawls_hall"
TEX_DIR = r"C:\Users\Tobin\Documents\Blender\PurdueMap\audit\rawls_hall\second_pass\textures"

# Building local orthogonal frame aligned to State St. (+0.625 deg CCW, exact GIS FID 69!)
THETA = math.radians(0.625)
COS_T, SIN_T = math.cos(THETA), math.sin(THETA)

# Exact 2018 3DEP LiDAR & 4-story floor elevations
Z_GROUND = 0.00
Z_L1 = 0.08
Z_L1_CEIL = 5.15
Z_L2 = 5.45
Z_L2_CEIL = 10.15
Z_L3 = 10.45
Z_L3_CEIL = 15.15
Z_L4 = 15.45
Z_L4_CEIL = 20.15
Z_ROOF = 20.45
Z_PARAPET = 21.05
Z_VAULT_EAVE = 24.85
Z_VAULT_PEAK = 28.00

MATS = {}
GLAZING_RECORDS = []
ROOT_OBJ = None


def uvz_to_local(u, v, z):
    """Map State-St.-aligned (u, v, z) into Rawls Hall local (x, y, z) around (0,0,0)."""
    return Vector((u * COS_T - v * SIN_T, u * SIN_T + v * COS_T, z))


def local_to_uv(x, y):
    return x * COS_T + y * SIN_T, -x * SIN_T + y * COS_T


def link_obj(obj, coll):
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    coll.objects.link(obj)
    if ROOT_OBJ is not None and obj != ROOT_OBJ:
        obj.parent = ROOT_OBJ
    return obj


def set_flat_uvs(bm, scale=0.5):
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


def make_box(coll, name, u0, u1, v0, v1, z0, z1, mat, uv_scale=0.5, bevel=0.0):
    if u1 <= u0 + 1e-5 or v1 <= v0 + 1e-5 or z1 <= z0 + 1e-5:
        return None
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    pts = [
        uvz_to_local(u0, v0, z0), uvz_to_local(u1, v0, z0),
        uvz_to_local(u1, v1, z0), uvz_to_local(u0, v1, z0),
        uvz_to_local(u0, v0, z1), uvz_to_local(u1, v0, z1),
        uvz_to_local(u1, v1, z1), uvz_to_local(u0, v1, z1),
    ]
    vs = [bm.verts.new(p) for p in pts]
    for f in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (2, 3, 7, 6), (1, 2, 6, 5), (3, 0, 4, 7)):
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


def make_prism(coll, name, pts_uv, z0, z1, mat, uv_scale=0.5):
    """Extrude CCW 2D polygon in (u, v) from z0 to z1."""
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    n = len(pts_uv)
    bot = [bm.verts.new(uvz_to_local(u, v, z0)) for (u, v) in pts_uv]
    top = [bm.verts.new(uvz_to_local(u, v, z1)) for (u, v) in pts_uv]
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


def make_quad_extrude_u(coll, name, u0, u1, pts_vz, mat, uv_scale=0.5):
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    n = len(pts_vz)
    w0 = [bm.verts.new(uvz_to_local(u0, v, z)) for (v, z) in pts_vz]
    w1 = [bm.verts.new(uvz_to_local(u1, v, z)) for (v, z) in pts_vz]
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


def make_quad_extrude_v(coll, name, v0, v1, pts_uz, mat, uv_scale=0.5):
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    n = len(pts_uz)
    s0 = [bm.verts.new(uvz_to_local(u, v0, z)) for (u, z) in pts_uz]
    s1 = [bm.verts.new(uvz_to_local(u, v1, z)) for (u, z) in pts_uz]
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
        bot.append(bm.verts.new(uvz_to_local(u + r0 * ca, v + r0 * sa, z0)))
        top.append(bm.verts.new(uvz_to_local(u + r1 * ca, v + r1 * sa, z1)))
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
    w0 = uvz_to_local(*p0_uvz)
    w1 = uvz_to_local(*p1_uvz)
    dv = w1 - w0
    if dv.length < 1e-5:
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
    """Crisp UV-mapped panel: p_bl is viewer's bottom-left, p_br is viewer's bottom-right."""
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    vs = [bm.verts.new(uvz_to_local(*p)) for p in (p_bl, p_br, p_tr, p_tl)]
    f = bm.faces.new(vs)
    uv_layer = bm.loops.layers.uv.verify()
    for loop, uv in zip(f.loops, ((0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0))):
        loop[uv_layer].uv = uv
    bm.to_mesh(me)
    bm.free()
    obj = bpy.data.objects.new(name, me)
    obj.data.materials.append(mat)
    return link_obj(obj, coll)


def make_glazing_pane(coll, name, p_bl, p_br, p_tr, p_tl, mat, out_dir_uv, frosted=False):
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    vs = [bm.verts.new(uvz_to_local(*p)) for p in (p_bl, p_br, p_tr, p_tl)]
    f = bm.faces.new(vs)
    out_w = Vector((out_dir_uv[0] * COS_T - out_dir_uv[1] * SIN_T,
                    out_dir_uv[0] * SIN_T + out_dir_uv[1] * COS_T, 0.0)).normalized()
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


def add_area_light(coll, name, u, v, z, sx, sy, energy, color=(1.0, 0.96, 0.88)):
    ld = bpy.data.lights.new(name, type='AREA')
    ld.shape = 'RECTANGLE'
    ld.size = sx
    ld.size_y = sy
    ld.energy = energy
    ld.color = color
    obj = bpy.data.objects.new(name, ld)
    p = uvz_to_local(u, v, z)
    obj.location = p
    obj.rotation_euler = (0.0, 0.0, THETA)
    obj.visible_camera = False
    obj.visible_glossy = False
    obj.visible_transmission = False
    return link_obj(obj, coll)


def _simple_mat(name, color, rough=0.5, metal=0.0, coat=0.0, emission=0.0, em_color=None):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = m.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metal
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = coat
    if emission > 0.0:
        bsdf.inputs["Emission Color"].default_value = (*(em_color or color), 1.0)
        bsdf.inputs["Emission Strength"].default_value = emission
    return m


def _img_mat(name, filename, rough=0.40, emission=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    tex = nt.nodes.new("ShaderNodeTexImage")
    img = bpy.data.images.load(os.path.join(TEX_DIR, filename), check_existing=True)
    img.pack()
    tex.image = img
    bsdf.inputs["Roughness"].default_value = rough
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    if emission > 0.0:
        nt.links.new(tex.outputs["Color"], bsdf.inputs["Emission Color"])
        bsdf.inputs["Emission Strength"].default_value = emission
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def _procedural_masonry(name, c1, c2, mortar, scale=2.2, bw=0.90, rh=0.35, ms=0.015, rough=0.84, bump_s=0.22):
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
    brk.inputs["Brick Width"].default_value = bw
    brk.inputs["Row Height"].default_value = rh
    brk.inputs["Mortar Size"].default_value = ms
    brk.inputs["Color1"].default_value = (*c1, 1.0)
    brk.inputs["Color2"].default_value = (*c2, 1.0)
    brk.inputs["Mortar"].default_value = (*mortar, 1.0)
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = bump_s
    bump.inputs["Distance"].default_value = 0.010
    nt.links.new(tc.outputs["UV"], brk.inputs["Vector"])
    nt.links.new(brk.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(brk.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    bsdf.inputs["Roughness"].default_value = rough
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def _clear_glass_mat(name="Mat_RAWL_ClearGlass", tint=(0.62, 0.78, 0.80)):
    """Single-sheet Backfacing architectural glazing (green-blue business curtain-wall tint!)."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    lp = nt.nodes.new("ShaderNodeLightPath")
    trans = nt.nodes.new("ShaderNodeBsdfTransparent")
    trans.inputs["Color"].default_value = (0.94, 0.97, 0.98, 1.0)
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (*tint, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.04
    bsdf.inputs["IOR"].default_value = 1.50
    bsdf.inputs["Transmission Weight"].default_value = 0.82
    bsdf.inputs["Alpha"].default_value = 0.34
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


def _frosted_glass_mat():
    """Double-sided milky frosted privacy glass (restrooms & State St. seafoam transoms)."""
    m = bpy.data.materials.new("Mat_RAWL_FrostedGlass")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    lp = nt.nodes.new("ShaderNodeLightPath")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (0.78, 0.86, 0.85, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.55
    bsdf.inputs["Transmission Weight"].default_value = 0.28
    transl = nt.nodes.new("ShaderNodeBsdfTranslucent")
    transl.inputs["Color"].default_value = (0.78, 0.86, 0.85, 1.0)
    trans = nt.nodes.new("ShaderNodeBsdfTransparent")
    trans.inputs["Color"].default_value = (0.80, 0.86, 0.86, 1.0)
    m1 = nt.nodes.new("ShaderNodeMixShader"); m1.inputs["Fac"].default_value = 0.45
    m2 = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(bsdf.outputs["BSDF"], m1.inputs[1])
    nt.links.new(transl.outputs["BSDF"], m1.inputs[2])
    nt.links.new(lp.outputs["Is Shadow Ray"], m2.inputs["Fac"])
    nt.links.new(m1.outputs["Shader"], m2.inputs[1])
    nt.links.new(trans.outputs["BSDF"], m2.inputs[2])
    nt.links.new(m2.outputs["Shader"], out.inputs["Surface"])
    return m


def build_materials():
    MATS.clear()
    # Ground-truth exterior materials (1:1 gsv_up_01..08!)
    MATS["limestone"] = _procedural_masonry("Mat_RAWL_Limestone", (0.64, 0.60, 0.52), (0.58, 0.54, 0.47), (0.45, 0.42, 0.37), scale=1.1, bw=1.1, rh=0.55, ms=0.012, rough=0.80, bump_s=0.14)
    MATS["tan_brick"] = _procedural_masonry("Mat_RAWL_TanBrick", (0.52, 0.44, 0.33), (0.46, 0.38, 0.28), (0.36, 0.31, 0.24), scale=4.2, bw=0.88, rh=0.22, ms=0.018, rough=0.84, bump_s=0.22)
    MATS["granite_plinth"] = _procedural_masonry("Mat_RAWL_GranitePlinth", (0.19, 0.19, 0.20), (0.16, 0.16, 0.17), (0.11, 0.11, 0.12), scale=1.4, bw=0.95, rh=0.48, ms=0.014, rough=0.36, bump_s=0.10)
    MATS["pinstripe"] = _simple_mat("Mat_RAWL_Pinstripe", (0.15, 0.12, 0.10), rough=0.82)
    MATS["slate_green"] = _simple_mat("Mat_RAWL_SlateGreen", (0.20, 0.29, 0.27), rough=0.38, metal=0.65)
    MATS["slate_dark"] = _simple_mat("Mat_RAWL_SlateDark", (0.10, 0.14, 0.14), rough=0.36, metal=0.72)
    MATS["vault_metal"] = _simple_mat("Mat_RAWL_VaultMetal", (0.54, 0.57, 0.59), rough=0.34, metal=0.78)
    MATS["roof_tpo"] = _simple_mat("Mat_RAWL_RoofTPO", (0.66, 0.65, 0.62), rough=0.88)
    MATS["clear_glass"] = _clear_glass_mat()
    MATS["frosted_glass"] = _frosted_glass_mat()
    MATS["seafoam_transom"] = _simple_mat("Mat_RAWL_SeafoamTransom", (0.48, 0.60, 0.58), rough=0.24, coat=0.35)
    MATS["concrete"] = _simple_mat("Mat_RAWL_Concrete", (0.48, 0.47, 0.44), rough=0.88)
    MATS["asphalt"] = _simple_mat("Mat_RAWL_Asphalt", (0.10, 0.10, 0.11), rough=0.92)
    MATS["grass"] = _simple_mat("Mat_RAWL_Grass", (0.08, 0.18, 0.05), rough=0.92)
    MATS["mulch"] = _simple_mat("Mat_RAWL_Mulch", (0.09, 0.06, 0.04), rough=0.94)
    MATS["bark"] = _simple_mat("Mat_RAWL_Bark", (0.11, 0.08, 0.055), rough=0.92)
    MATS["leaf_1"] = _simple_mat("Mat_RAWL_Leaf1", (0.055, 0.155, 0.040), rough=0.66)
    MATS["leaf_2"] = _simple_mat("Mat_RAWL_Leaf2", (0.095, 0.225, 0.055), rough=0.64)
    MATS["leaf_3"] = _simple_mat("Mat_RAWL_Leaf3", (0.150, 0.285, 0.070), rough=0.62)

    # Interior business-school finishes (AgX calibrated!)
    MATS["subway_tile"] = _procedural_masonry("Mat_RAWL_SubwayTile", (0.91, 0.92, 0.90), (0.88, 0.89, 0.88), (0.64, 0.66, 0.65), scale=5.5, bw=0.85, rh=0.34, ms=0.020, rough=0.18, bump_s=0.14)
    MATS["floor_tile"] = _procedural_masonry("Mat_RAWL_FloorTile", (0.72, 0.70, 0.66), (0.68, 0.66, 0.62), (0.48, 0.46, 0.44), scale=3.0, bw=0.80, rh=0.80, ms=0.015, rough=0.30, bump_s=0.08)
    MATS["terrazzo"] = _simple_mat("Mat_RAWL_Terrazzo", (0.66, 0.63, 0.58), rough=0.26, coat=0.22)
    MATS["wall_cream"] = _simple_mat("Mat_RAWL_WallCream", (0.84, 0.81, 0.76), rough=0.80)
    MATS["ceil_white"] = _simple_mat("Mat_RAWL_CeilWhite", (0.90, 0.89, 0.87), rough=0.86)
    MATS["oak"] = _simple_mat("Mat_RAWL_Oak", (0.30, 0.17, 0.075), rough=0.40, coat=0.16)
    MATS["walnut"] = _simple_mat("Mat_RAWL_Walnut", (0.14, 0.075, 0.035), rough=0.36, coat=0.20)
    MATS["mahogany"] = _simple_mat("Mat_RAWL_Mahogany", (0.20, 0.065, 0.035), rough=0.34, coat=0.22)
    MATS["carpet_charcoal"] = _simple_mat("Mat_RAWL_CarpetCharcoal", (0.14, 0.15, 0.16), rough=0.92)
    MATS["carpet_gold"] = _simple_mat("Mat_RAWL_CarpetGold", (0.38, 0.30, 0.14), rough=0.90)
    MATS["leather_black"] = _simple_mat("Mat_RAWL_LeatherBlack", (0.04, 0.04, 0.045), rough=0.32, coat=0.18)
    MATS["fabric_gold"] = _simple_mat("Mat_RAWL_FabricGold", (0.50, 0.38, 0.16), rough=0.84)
    MATS["fabric_navy"] = _simple_mat("Mat_RAWL_FabricNavy", (0.07, 0.14, 0.26), rough=0.84)
    MATS["fabric_sage"] = _simple_mat("Mat_RAWL_FabricSage", (0.16, 0.26, 0.22), rough=0.84)
    MATS["old_gold"] = _simple_mat("Mat_RAWL_OldGold", (0.72, 0.56, 0.22), rough=0.28, metal=0.90)
    MATS["steel"] = _simple_mat("Mat_RAWL_Steel", (0.56, 0.59, 0.62), rough=0.24, metal=0.92)
    MATS["chrome"] = _simple_mat("Mat_RAWL_Chrome", (0.84, 0.86, 0.88), rough=0.12, metal=0.96)
    MATS["black_metal"] = _simple_mat("Mat_RAWL_BlackMetal", (0.04, 0.04, 0.045), rough=0.36, metal=0.88)
    MATS["porcelain"] = _simple_mat("Mat_RAWL_Porcelain", (0.94, 0.95, 0.96), rough=0.12, coat=0.35)
    MATS["mirror"] = _simple_mat("Mat_RAWL_Mirror", (0.92, 0.94, 0.96), rough=0.03, metal=0.98)
    MATS["granite_cnt"] = _simple_mat("Mat_RAWL_GraniteCnt", (0.16, 0.17, 0.18), rough=0.22, coat=0.28)
    MATS["partition_gray"] = _simple_mat("Mat_RAWL_StallGray", (0.48, 0.49, 0.50), rough=0.45)
    MATS["lamp_opal"] = _simple_mat("Mat_RAWL_LampOpal", (0.99, 0.96, 0.88), rough=0.22, emission=2.2, em_color=(1.0, 0.94, 0.82))
    MATS["glass_accent_blue"] = _simple_mat("Mat_RAWL_RailBlue", (0.18, 0.46, 0.78), rough=0.2)
    MATS["glass_accent_orange"] = _simple_mat("Mat_RAWL_RailOrange", (0.84, 0.42, 0.08), rough=0.2)
    MATS["glass_accent_green"] = _simple_mat("Mat_RAWL_RailGreen", (0.24, 0.68, 0.22), rough=0.2)
    MATS["book_red"] = _simple_mat("Mat_RAWL_BookRed", (0.38, 0.07, 0.07), rough=0.72)
    MATS["book_blue"] = _simple_mat("Mat_RAWL_BookBlue", (0.08, 0.16, 0.36), rough=0.72)
    MATS["book_gold"] = _simple_mat("Mat_RAWL_BookGold", (0.58, 0.42, 0.10), rough=0.70)

    # All 18 crisp packed RGBA textures
    MATS["tex_lintel"] = _img_mat("Mat_Tex_RawlsLintel", "ext_rawls_lintel.png", rough=0.78)
    MATS["tex_banner"] = _img_mat("Mat_Tex_AtriumBanner", "int_atrium_banner.png", rough=0.65)
    MATS["tex_1086_l"] = _img_mat("Mat_Tex_1086Left", "int_1086_screen_left.png", rough=0.25, emission=0.85)
    MATS["tex_1086_r"] = _img_mat("Mat_Tex_1086Right", "int_1086_screen_right.png", rough=0.25, emission=0.85)
    MATS["tex_ticker"] = _img_mat("Mat_Tex_Ticker", "int_trading_ticker.png", rough=0.20, emission=1.35)
    MATS["tex_trading_dash"] = _img_mat("Mat_Tex_TradingDash", "int_trading_dashboard.png", rough=0.22, emission=0.90)
    MATS["tex_bloomberg"] = _img_mat("Mat_Tex_Bloomberg", "int_bloomberg_mon.png", rough=0.20, emission=0.85)
    MATS["tex_bloomberg2"] = _img_mat("Mat_Tex_Bloomberg2", "int_bloomberg_mon2.png", rough=0.20, emission=0.85)
    MATS["tex_cafe_menu"] = _img_mat("Mat_Tex_CafeMenu", "int_cafe_menu.png", rough=0.40)
    MATS["tex_boardroom"] = _img_mat("Mat_Tex_Boardroom", "int_boardroom_screen.png", rough=0.22, emission=0.85)
    MATS["tex_directory"] = _img_mat("Mat_Tex_Directory", "int_directory.png", rough=0.35, emission=0.35)
    MATS["tex_skywalk"] = _img_mat("Mat_Tex_SkywalkSign", "int_skywalk_sign.png", rough=0.35, emission=0.40)
    MATS["tex_skywalk_plaque"] = _img_mat("Mat_Tex_SkywalkPlaque", "int_skywalk_plaque.png", rough=0.35)
    MATS["tex_whiteboard"] = _img_mat("Mat_Tex_SeminarWB", "int_seminar_whiteboard.png", rough=0.22)
    MATS["tex_career"] = _img_mat("Mat_Tex_CareerWall", "int_career_wall.png", rough=0.55)
    MATS["tex_art_bell"] = _img_mat("Mat_Tex_ArtBell", "int_art_bell_tower.png", rough=0.45)
    MATS["tex_art_dawn"] = _img_mat("Mat_Tex_ArtDawn", "int_art_campus_dawn.png", rough=0.45)
    MATS["tex_art_state"] = _img_mat("Mat_Tex_ArtState", "int_art_state_street.png", rough=0.45)
    MATS["tex_laptop"] = _img_mat("Mat_Tex_Laptop", "int_laptop_screen.png", rough=0.20, emission=0.75)
    MATS["tex_exit"] = _img_mat("Mat_Tex_Exit", "int_exit_sign.png", rough=0.28, emission=1.10)
    return MATS
