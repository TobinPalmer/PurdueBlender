"""Core WORLD-coordinate constants, AgX-calibrated PBR shaders, and clean geometry
helpers for Rank 112: Sigma Phi Epsilon (massing_house_301841250_d63b09a, kind = massing)."""

import math
import os
import bpy
import bmesh
from mathutils import Vector

BUILDING_ID = "massing_house_301841250_d63b09a"
SCENE_NAME = f"Building_{BUILDING_ID}"
COLL_NAME = f"Asset_{BUILDING_ID}"
ROOT_NAME = f"AssetRoot_{BUILDING_ID}"
TEX_DIR = r"C:\Users\Tobin\Documents\Blender\PurdueMap\audit\massing_house_301841250_d63b09a\second_pass\textures"

# Exact cardinal WORLD-coordinate elevations matching 2018 3DEP LiDAR (main ridge 13.80 m!)
Z_GROUND = 0.00
Z_L1 = 0.35
Z_L1_CEIL = 3.75
Z_L2 = 4.05
Z_L2_CEIL = 7.15
Z_L3 = 7.45
Z_EAVE_MAIN = 8.85      # Historic clay-tile eave height (matches gsv_02..06!)
Z_RIDGE_MAIN = 13.70    # Historic N-S clay-tile peak ridge (LiDAR 13.80 m!)
Z_EAVE_SOUTH = 9.65     # South 3-story wing top wall eave (LiDAR 9.76-9.89 m!)
Z_SKYLIGHT_PEAK = 11.10 # South central peaked skylight ridge (LiDAR 11.09 m!)
Z_L3_CEIL = 10.35       # Drywall-lined Level 3 attic ceiling (cleanly below clay tile & skylight!)

MATS = {}
GLAZING_RECORDS = []
ROOT_OBJ = None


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


def make_box(coll, name, x0, x1, y0, y1, z0, z1, mat, uv_scale=0.5, bevel=0.0):
    if x1 <= x0 + 1e-5 or y1 <= y0 + 1e-5 or z1 <= z0 + 1e-5:
        return None
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    pts = [
        Vector((x0, y0, z0)), Vector((x1, y0, z0)), Vector((x1, y1, z0)), Vector((x0, y1, z0)),
        Vector((x0, y0, z1)), Vector((x1, y0, z1)), Vector((x1, y1, z1)), Vector((x0, y1, z1)),
    ]
    vs = [bm.verts.new(p) for p in pts]
    for f in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (2, 3, 7, 6), (1, 2, 6, 5), (3, 0, 4, 7)):
        bm.faces.new([vs[i] for i in f])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if bevel > 0.0:
        bmesh.ops.bevel(bm, geom=list(bm.edges), offset=bevel, segments=2, affect='EDGES', clamp_overlap=True)
    set_flat_uvs(bm, uv_scale)
    bm.to_mesh(me); bm.free()
    obj = bpy.data.objects.new(name, me)
    if mat:
        obj.data.materials.append(mat)
    return link_obj(obj, coll)


def make_prism(coll, name, pts_xy, z0, z1, mat, uv_scale=0.5):
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    n = len(pts_xy)
    bot = [bm.verts.new(Vector((x, y, z0))) for (x, y) in pts_xy]
    top = [bm.verts.new(Vector((x, y, z1))) for (x, y) in pts_xy]
    bm.faces.new(list(reversed(bot)))
    bm.faces.new(top)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new([bot[i], bot[j], top[j], top[i]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    set_flat_uvs(bm, uv_scale)
    bm.to_mesh(me); bm.free()
    obj = bpy.data.objects.new(name, me)
    if mat:
        obj.data.materials.append(mat)
    return link_obj(obj, coll)


def make_extrude_x(coll, name, x0, x1, pts_yz, mat, uv_scale=0.5):
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    n = len(pts_yz)
    w0 = [bm.verts.new(Vector((x0, y, z))) for (y, z) in pts_yz]
    w1 = [bm.verts.new(Vector((x1, y, z))) for (y, z) in pts_yz]
    bm.faces.new(list(reversed(w0)))
    bm.faces.new(w1)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new([w0[i], w0[j], w1[j], w1[i]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    set_flat_uvs(bm, uv_scale)
    bm.to_mesh(me); bm.free()
    obj = bpy.data.objects.new(name, me)
    if mat:
        obj.data.materials.append(mat)
    return link_obj(obj, coll)


def make_extrude_y(coll, name, y0, y1, pts_xz, mat, uv_scale=0.5):
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    n = len(pts_xz)
    s0 = [bm.verts.new(Vector((x, y0, z))) for (x, z) in pts_xz]
    s1 = [bm.verts.new(Vector((x, y1, z))) for (x, z) in pts_xz]
    bm.faces.new(list(reversed(s0)))
    bm.faces.new(s1)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new([s0[i], s0[j], s1[j], s1[i]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    set_flat_uvs(bm, uv_scale)
    bm.to_mesh(me); bm.free()
    obj = bpy.data.objects.new(name, me)
    if mat:
        obj.data.materials.append(mat)
    return link_obj(obj, coll)


def make_hip_roof(coll, name, x0, x1, y0, y1, z_bot, z_top, inset_x, inset_y, mat, uv_scale=0.6):
    """Watertight hipped or jerkinhead roof solid (bottom rect -> inset top ridge/deck)."""
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    b0 = bm.verts.new(Vector((x0, y0, z_bot)))
    b1 = bm.verts.new(Vector((x1, y0, z_bot)))
    b2 = bm.verts.new(Vector((x1, y1, z_bot)))
    b3 = bm.verts.new(Vector((x0, y1, z_bot)))
    tx0, tx1 = x0 + inset_x, x1 - inset_x
    ty0, ty1 = y0 + inset_y, y1 - inset_y
    if tx1 < tx0 + 0.04:
        xm = 0.5 * (x0 + x1); tx0, tx1 = xm - 0.02, xm + 0.02
    if ty1 < ty0 + 0.04:
        ym = 0.5 * (y0 + y1); ty0, ty1 = ym - 0.02, ym + 0.02
    t0 = bm.verts.new(Vector((tx0, ty0, z_top)))
    t1 = bm.verts.new(Vector((tx1, ty0, z_top)))
    t2 = bm.verts.new(Vector((tx1, ty1, z_top)))
    t3 = bm.verts.new(Vector((tx0, ty1, z_top)))
    bm.faces.new([b3, b2, b1, b0])
    bm.faces.new([t0, t1, t2, t3])
    bm.faces.new([b0, b1, t1, t0])
    bm.faces.new([b1, b2, t2, t1])
    bm.faces.new([b2, b3, t3, t2])
    bm.faces.new([b3, b0, t0, t3])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    set_flat_uvs(bm, uv_scale)
    bm.to_mesh(me); bm.free()
    obj = bpy.data.objects.new(name, me)
    if mat:
        obj.data.materials.append(mat)
    return link_obj(obj, coll)


def make_cyl(coll, name, xc, yc, z0, z1, r0, r1=None, segs=16, mat=None):
    if r1 is None:
        r1 = r0
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bot, top = [], []
    for i in range(segs):
        a = 2.0 * math.pi * i / segs
        ca, sa = math.cos(a), math.sin(a)
        bot.append(bm.verts.new(Vector((xc + r0 * ca, yc + r0 * sa, z0))))
        top.append(bm.verts.new(Vector((xc + r1 * ca, yc + r1 * sa, z1))))
    bm.faces.new(list(reversed(bot)))
    bm.faces.new(top)
    for i in range(segs):
        j = (i + 1) % segs
        bm.faces.new([bot[i], bot[j], top[j], top[i]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    set_flat_uvs(bm, 0.8)
    bm.to_mesh(me); bm.free()
    obj = bpy.data.objects.new(name, me)
    for p in obj.data.polygons:
        p.use_smooth = True
    if mat:
        obj.data.materials.append(mat)
    return link_obj(obj, coll)


def make_sphere(coll, name, xc, yc, zc, r, mat, segs=16):
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=segs, v_segments=10, radius=r)
    bmesh.ops.translate(bm, verts=bm.verts, vec=Vector((xc, yc, zc)))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me); bm.free()
    obj = bpy.data.objects.new(name, me)
    for p in obj.data.polygons:
        p.use_smooth = True
    if mat:
        obj.data.materials.append(mat)
    return link_obj(obj, coll)


def make_tube(coll, name, p0, p1, r, segs=10, mat=None):
    w0, w1 = Vector(p0), Vector(p1)
    dv = w1 - w0
    if dv.length < 1e-4:
        return None
    za = dv.normalized()
    ref = Vector((0, 0, 1)) if abs(za.z) < 0.95 else Vector((1, 0, 0))
    xa = ref.cross(za).normalized()
    ya = za.cross(xa).normalized()
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    v0, v1 = [], []
    for i in range(segs):
        a = 2.0 * math.pi * i / segs
        ca, sa = math.cos(a), math.sin(a)
        v0.append(bm.verts.new(w0 + (xa * ca + ya * sa) * r))
        v1.append(bm.verts.new(w1 + (xa * ca + ya * sa) * r))
    bm.faces.new(list(reversed(v0)))
    bm.faces.new(v1)
    for i in range(segs):
        j = (i + 1) % segs
        bm.faces.new([v0[i], v0[j], v1[j], v1[i]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me); bm.free()
    obj = bpy.data.objects.new(name, me)
    for p in obj.data.polygons:
        p.use_smooth = True
    if mat:
        obj.data.materials.append(mat)
    return link_obj(obj, coll)


def make_textured_panel(coll, name, p_bl, p_br, p_tr, p_tl, mat):
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    vs = [bm.verts.new(Vector(p)) for p in (p_bl, p_br, p_tr, p_tl)]
    f = bm.faces.new(vs)
    uv_layer = bm.loops.layers.uv.verify()
    for loop, uv in zip(f.loops, ((0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0))):
        loop[uv_layer].uv = uv
    bm.to_mesh(me); bm.free()
    obj = bpy.data.objects.new(name, me)
    obj.data.materials.append(mat)
    return link_obj(obj, coll)


def make_glazing_pane(coll, name, p_bl, p_br, p_tr, p_tl, mat, out_xy, frosted=False):
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    vs = [bm.verts.new(Vector(p)) for p in (p_bl, p_br, p_tr, p_tl)]
    f = bm.faces.new(vs)
    out_v = Vector((out_xy[0], out_xy[1], 0.0)).normalized()
    if f.normal.dot(out_v) < 0:
        f.normal_flip()
    uv_layer = bm.loops.layers.uv.verify()
    for loop, uv in zip(f.loops, ((0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0))):
        loop[uv_layer].uv = uv
    bm.to_mesh(me); bm.free()
    obj = bpy.data.objects.new(name, me)
    obj.data.materials.append(mat)
    link_obj(obj, coll)
    cx = 0.25 * (p_bl[0] + p_br[0] + p_tr[0] + p_tl[0])
    cy = 0.25 * (p_bl[1] + p_br[1] + p_tr[1] + p_tl[1])
    cz = 0.25 * (p_bl[2] + p_br[2] + p_tr[2] + p_tl[2])
    GLAZING_RECORDS.append({"name": name, "center_xyz": [cx, cy, cz], "out_xy": [out_xy[0], out_xy[1]], "frosted": frosted})
    return obj


def add_area_light(coll, name, x, y, z, sx, sy, energy, color=(1.0, 0.96, 0.88)):
    ld = bpy.data.lights.new(name, type='AREA')
    ld.shape = 'RECTANGLE'
    ld.size = sx
    ld.size_y = sy
    ld.energy = energy
    ld.color = color
    lo = bpy.data.objects.new(name, ld)
    lo.location = Vector((x, y, z))
    lo.visible_camera = False
    lo.visible_glossy = False
    lo.visible_transmission = False
    return link_obj(lo, coll)


def _simple_mat(name, col, rough=0.6, metal=0.0, coat=0.0, emission=0.0, em_color=None):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = m.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (*col, 1.0)
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metal
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = coat
    if emission > 0.0 and "Emission Strength" in bsdf.inputs:
        bsdf.inputs["Emission Color"].default_value = (*(em_color or col), 1.0)
        bsdf.inputs["Emission Strength"].default_value = emission
    return m


def _procedural_masonry(name, col1, col2, mortar, scale=4.2, bw=0.90, rh=0.22, ms=0.018, rough=0.84, bump_s=0.25):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    br = nt.nodes.new("ShaderNodeTexBrick")
    br.inputs["Color1"].default_value = (*col1, 1.0)
    br.inputs["Color2"].default_value = (*col2, 1.0)
    br.inputs["Mortar"].default_value = (*mortar, 1.0)
    br.inputs["Scale"].default_value = scale
    br.inputs["Brick Width"].default_value = bw
    br.inputs["Row Height"].default_value = rh
    br.inputs["Mortar Size"].default_value = ms
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = bump_s
    bp.inputs["Distance"].default_value = 0.015
    bsdf.inputs["Roughness"].default_value = rough
    nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], br.inputs["Vector"])
    nt.links.new(br.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(br.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
    return m


def _img_mat(name, fname, rough=0.45, emission=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    tex = nt.nodes.new("ShaderNodeTexImage")
    img = bpy.data.images.load(os.path.join(TEX_DIR, fname), check_existing=True)
    img.pack()
    tex.image = img
    bsdf.inputs["Roughness"].default_value = rough
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    if emission > 0.0:
        nt.links.new(tex.outputs["Color"], bsdf.inputs["Emission Color"])
        bsdf.inputs["Emission Strength"].default_value = emission
    return m


def _clear_glass_mat():
    m = bpy.data.materials.new("Mat_SigEp_ClearGlass")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    geom = nt.nodes.new("ShaderNodeNewGeometry")
    lp = nt.nodes.new("ShaderNodeLightPath")
    trans = nt.nodes.new("ShaderNodeBsdfTransparent")
    trans.inputs["Color"].default_value = (0.94, 0.97, 0.98, 1.0)
    gloss = nt.nodes.new("ShaderNodeBsdfGlossy")
    gloss.inputs["Color"].default_value = (0.76, 0.84, 0.88, 1.0)
    gloss.inputs["Roughness"].default_value = 0.05
    fr = nt.nodes.new("ShaderNodeFresnel")
    fr.inputs["IOR"].default_value = 1.46
    mul = nt.nodes.new("ShaderNodeMath"); mul.operation = 'MULTIPLY'
    mul.inputs[1].default_value = 0.28
    nt.links.new(fr.outputs["Fac"], mul.inputs[0])
    m1 = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(mul.outputs["Value"], m1.inputs["Fac"])
    nt.links.new(trans.outputs["BSDF"], m1.inputs[1])
    nt.links.new(gloss.outputs["BSDF"], m1.inputs[2])
    m2 = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(geom.outputs["Backfacing"], m2.inputs["Fac"])
    nt.links.new(m1.outputs["Shader"], m2.inputs[1])
    nt.links.new(trans.outputs["BSDF"], m2.inputs[2])
    m3 = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(lp.outputs["Is Shadow Ray"], m3.inputs["Fac"])
    nt.links.new(m2.outputs["Shader"], m3.inputs[1])
    nt.links.new(trans.outputs["BSDF"], m3.inputs[2])
    nt.links.new(m3.outputs["Shader"], out.inputs["Surface"])
    return m


def _frosted_glass_mat():
    m = bpy.data.materials.new("Mat_SigEp_FrostedGlass")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    lp = nt.nodes.new("ShaderNodeLightPath")
    trans = nt.nodes.new("ShaderNodeBsdfTransparent")
    trans.inputs["Color"].default_value = (0.90, 0.93, 0.94, 1.0)
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (0.86, 0.90, 0.92, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.55
    m1 = nt.nodes.new("ShaderNodeMixShader"); m1.inputs["Fac"].default_value = 0.45
    nt.links.new(trans.outputs["BSDF"], m1.inputs[1])
    nt.links.new(bsdf.outputs["BSDF"], m1.inputs[2])
    m2 = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(lp.outputs["Is Shadow Ray"], m2.inputs["Fac"])
    nt.links.new(m1.outputs["Shader"], m2.inputs[1])
    nt.links.new(trans.outputs["BSDF"], m2.inputs[2])
    nt.links.new(m2.outputs["Shader"], out.inputs["Surface"])
    return m


def build_materials():
    MATS.clear()
    # Ground-truth 1920s Arts & Crafts / Tudor-Mission Revival exterior materials (1:1 gsv_01..06!)
    MATS["brick_dark"] = _procedural_masonry("Mat_SigEp_DarkBrick", (0.24, 0.11, 0.08), (0.16, 0.075, 0.055), (0.38, 0.34, 0.30), scale=4.4, bw=0.88, rh=0.22, ms=0.018, rough=0.84, bump_s=0.26)
    MATS["brick_south"] = _procedural_masonry("Mat_SigEp_SouthBrick", (0.36, 0.23, 0.15), (0.28, 0.17, 0.11), (0.44, 0.40, 0.35), scale=4.4, bw=0.88, rh=0.22, ms=0.018, rough=0.84, bump_s=0.24)
    MATS["clay_tile"] = _procedural_masonry("Mat_SigEp_ClayTile", (0.48, 0.125, 0.075), (0.40, 0.095, 0.055), (0.22, 0.055, 0.035), scale=5.2, bw=0.38, rh=0.55, ms=0.032, rough=0.64, bump_s=0.38)
    MATS["metal_roof_red"] = _simple_mat("Mat_SigEp_MetalRoofRed", (0.26, 0.075, 0.065), rough=0.42, metal=0.55)
    MATS["copper_patina"] = _simple_mat("Mat_SigEp_CopperPatina", (0.30, 0.46, 0.40), rough=0.46, metal=0.45)
    MATS["stucco"] = _simple_mat("Mat_SigEp_Stucco", (0.64, 0.56, 0.44), rough=0.88)
    MATS["timber"] = _simple_mat("Mat_SigEp_HalfTimber", (0.14, 0.085, 0.052), rough=0.72)
    MATS["limestone"] = _procedural_masonry("Mat_SigEp_Limestone", (0.68, 0.64, 0.56), (0.62, 0.58, 0.50), (0.48, 0.45, 0.40), scale=1.4, bw=1.0, rh=0.50, ms=0.014, rough=0.78, bump_s=0.14)
    MATS["retaining_stone"] = _procedural_masonry("Mat_SigEp_RetStone", (0.28, 0.21, 0.15), (0.22, 0.16, 0.11), (0.14, 0.11, 0.09), scale=2.2, bw=0.90, rh=0.36, ms=0.022, rough=0.88, bump_s=0.30)
    MATS["bronze_dark"] = _simple_mat("Mat_SigEp_DarkBronze", (0.06, 0.055, 0.052), rough=0.38, metal=0.72)
    MATS["iron_black"] = _simple_mat("Mat_SigEp_BlackIron", (0.04, 0.04, 0.045), rough=0.36, metal=0.86)
    MATS["door_red"] = _simple_mat("Mat_SigEp_RedDoor", (0.38, 0.045, 0.055), rough=0.34, coat=0.22)
    MATS["walk_brick"] = _procedural_masonry("Mat_SigEp_WalkBrick", (0.36, 0.14, 0.10), (0.30, 0.11, 0.08), (0.44, 0.40, 0.35), scale=5.5, bw=0.70, rh=0.35, ms=0.022, rough=0.86, bump_s=0.18)
    MATS["concrete"] = _simple_mat("Mat_SigEp_Concrete", (0.50, 0.49, 0.46), rough=0.88)
    MATS["asphalt"] = _simple_mat("Mat_SigEp_Asphalt", (0.10, 0.10, 0.11), rough=0.92)
    MATS["sand"] = _simple_mat("Mat_SigEp_VolleySand", (0.64, 0.56, 0.42), rough=0.94)
    MATS["grass"] = _simple_mat("Mat_SigEp_Grass", (0.075, 0.175, 0.048), rough=0.92)
    MATS["mulch"] = _simple_mat("Mat_SigEp_Mulch", (0.09, 0.06, 0.04), rough=0.94)
    MATS["bark"] = _simple_mat("Mat_SigEp_Bark", (0.11, 0.08, 0.055), rough=0.92)
    MATS["leaf_1"] = _simple_mat("Mat_SigEp_Leaf1", (0.055, 0.155, 0.040), rough=0.66)
    MATS["leaf_2"] = _simple_mat("Mat_SigEp_Leaf2", (0.095, 0.225, 0.055), rough=0.64)
    MATS["spruce"] = _simple_mat("Mat_SigEp_BlueSpruce", (0.08, 0.18, 0.17), rough=0.76)
    MATS["redbud"] = _simple_mat("Mat_SigEp_RedbudPink", (0.48, 0.14, 0.34), rough=0.72)
    MATS["clear_glass"] = _clear_glass_mat()
    MATS["frosted_glass"] = _frosted_glass_mat()

    # Interior fraternity house finishes (100% plaster/wood/tile lined!)
    MATS["wall_cream"] = _simple_mat("Mat_SigEp_WallCream", (0.86, 0.83, 0.77), rough=0.80)
    MATS["ceil_white"] = _simple_mat("Mat_SigEp_CeilWhite", (0.91, 0.90, 0.88), rough=0.86)
    MATS["oak_floor"] = _procedural_masonry("Mat_SigEp_OakFloor", (0.34, 0.20, 0.095), (0.28, 0.16, 0.075), (0.16, 0.09, 0.04), scale=3.8, bw=1.8, rh=0.14, ms=0.012, rough=0.34, bump_s=0.08)
    MATS["oak"] = _simple_mat("Mat_SigEp_Oak", (0.30, 0.17, 0.08), rough=0.38, coat=0.18)
    MATS["walnut"] = _simple_mat("Mat_SigEp_Walnut", (0.13, 0.07, 0.035), rough=0.34, coat=0.22)
    MATS["mahogany"] = _simple_mat("Mat_SigEp_Mahogany", (0.18, 0.055, 0.032), rough=0.32, coat=0.22)
    MATS["ebony"] = _simple_mat("Mat_SigEp_PianoEbony", (0.02, 0.02, 0.024), rough=0.08, coat=0.65)
    MATS["subway_tile"] = _procedural_masonry("Mat_SigEp_SubwayTile", (0.91, 0.92, 0.90), (0.88, 0.89, 0.88), (0.64, 0.66, 0.65), scale=5.5, bw=0.85, rh=0.34, ms=0.020, rough=0.18, bump_s=0.14)
    MATS["floor_tile"] = _procedural_masonry("Mat_SigEp_FloorTile", (0.76, 0.74, 0.70), (0.68, 0.66, 0.62), (0.48, 0.46, 0.44), scale=3.2, bw=0.80, rh=0.80, ms=0.015, rough=0.28, bump_s=0.08)
    MATS["kitchen_tile"] = _procedural_masonry("Mat_SigEp_KitchenTile", (0.82, 0.80, 0.76), (0.22, 0.24, 0.26), (0.42, 0.42, 0.42), scale=2.6, bw=0.50, rh=0.50, ms=0.014, rough=0.32, bump_s=0.06)
    MATS["granite_cnt"] = _simple_mat("Mat_SigEp_GraniteCnt", (0.16, 0.17, 0.18), rough=0.22, coat=0.28)
    MATS["porcelain"] = _simple_mat("Mat_SigEp_Porcelain", (0.94, 0.95, 0.96), rough=0.12, coat=0.35)
    MATS["mirror"] = _simple_mat("Mat_SigEp_Mirror", (0.92, 0.94, 0.96), rough=0.03, metal=0.98)
    MATS["steel"] = _simple_mat("Mat_SigEp_Steel", (0.58, 0.60, 0.63), rough=0.24, metal=0.92)
    MATS["chrome"] = _simple_mat("Mat_SigEp_Chrome", (0.85, 0.87, 0.89), rough=0.12, metal=0.96)
    MATS["brass"] = _simple_mat("Mat_SigEp_Brass", (0.74, 0.56, 0.20), rough=0.24, metal=0.92)
    MATS["leather_cognac"] = _simple_mat("Mat_SigEp_Cognac", (0.30, 0.13, 0.055), rough=0.36, coat=0.16)
    MATS["fabric_purple"] = _simple_mat("Mat_SigEp_Purple", (0.18, 0.055, 0.24), rough=0.84)
    MATS["fabric_red"] = _simple_mat("Mat_SigEp_Red", (0.42, 0.06, 0.08), rough=0.84)
    MATS["fabric_gold"] = _simple_mat("Mat_SigEp_Gold", (0.56, 0.42, 0.14), rough=0.84)
    MATS["fabric_cream"] = _simple_mat("Mat_SigEp_CreamBed", (0.86, 0.83, 0.76), rough=0.86)
    MATS["felt_green"] = _simple_mat("Mat_SigEp_PoolFelt", (0.04, 0.26, 0.11), rough=0.88)
    MATS["carpet_charcoal"] = _simple_mat("Mat_SigEp_Carpet", (0.14, 0.15, 0.17), rough=0.92)
    MATS["partition_gray"] = _simple_mat("Mat_SigEp_StallGray", (0.48, 0.49, 0.50), rough=0.45)
    MATS["lamp_opal"] = _simple_mat("Mat_SigEp_LampOpal", (0.99, 0.96, 0.86), rough=0.22, emission=2.4, em_color=(1.0, 0.94, 0.80))
    MATS["ember_glow"] = _simple_mat("Mat_SigEp_Ember", (1.0, 0.36, 0.05), rough=0.45, emission=6.5, em_color=(1.0, 0.42, 0.06))
    MATS["firewood"] = _simple_mat("Mat_SigEp_Firewood", (0.06, 0.04, 0.03), rough=0.94)
    MATS["book_red"] = _simple_mat("Mat_SigEp_BookRed", (0.38, 0.07, 0.07), rough=0.72)
    MATS["book_blue"] = _simple_mat("Mat_SigEp_BookBlue", (0.08, 0.16, 0.36), rough=0.72)
    MATS["book_purple"] = _simple_mat("Mat_SigEp_BookPurple", (0.22, 0.07, 0.28), rough=0.72)

    # All 18 packed RGBA textures
    MATS["tex_monument"] = _img_mat("Mat_Tex_SigEpMonument", "ext_monument_sign.png", rough=0.76)
    MATS["tex_north_spe"] = _img_mat("Mat_Tex_NorthSPE", "ext_north_spe.png", rough=0.40)
    MATS["tex_lintel"] = _img_mat("Mat_Tex_EntryLintel", "ext_entry_lintel.png", rough=0.76)
    MATS["tex_crest"] = _img_mat("Mat_Tex_SigEpCrest", "ext_sigep_crest.png", rough=0.35, emission=0.35)
    MATS["tex_flag_us"] = _img_mat("Mat_Tex_FlagUS", "ext_flag_us.png", rough=0.72)
    MATS["tex_flag_in"] = _img_mat("Mat_Tex_FlagIN", "ext_flag_indiana.png", rough=0.72)
    MATS["tex_flag_spe"] = _img_mat("Mat_Tex_FlagSPE", "ext_flag_sigep.png", rough=0.72)
    MATS["tex_charter"] = _img_mat("Mat_Tex_Charter", "int_charter_plaque.png", rough=0.50)
    MATS["tex_composite"] = _img_mat("Mat_Tex_Composite", "int_composite.png", rough=0.40)
    MATS["tex_balanced"] = _img_mat("Mat_Tex_BalancedMan", "int_balanced_man.png", rough=0.30, emission=0.45)
    MATS["tex_whiteboard"] = _img_mat("Mat_Tex_StudyWB", "int_study_whiteboard.png", rough=0.22)
    MATS["tex_banner"] = _img_mat("Mat_Tex_ChapterBanner", "int_chapter_banner.png", rough=0.68)
    MATS["tex_art_bell"] = _img_mat("Mat_Tex_ArtBell", "int_art_bell_tower.png", rough=0.45)
    MATS["tex_art_waldron"] = _img_mat("Mat_Tex_ArtWaldron", "int_art_waldron.png", rough=0.45)
    MATS["tex_art_autumn"] = _img_mat("Mat_Tex_ArtAutumn", "int_art_autumn.png", rough=0.45)
    MATS["tex_laptop"] = _img_mat("Mat_Tex_Laptop", "int_laptop_screen.png", rough=0.20, emission=0.75)
    MATS["tex_exit"] = _img_mat("Mat_Tex_Exit", "int_exit_sign.png", rough=0.28, emission=1.10)
    MATS["tex_foyer_rug"] = _img_mat("Mat_Tex_FoyerRug", "int_foyer_rug.png", rough=0.90)
    return MATS
