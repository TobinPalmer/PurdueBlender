import bpy, bmesh, os, json, math, hashlib
from collections import defaultdict
from mathutils import Vector

ASSET = "modular/buildings/massing_st_thomas_aquinas_5535390.blend"
REV_DIR = os.path.abspath("audit/massing_st_thomas_aquinas_5535390/second_pass/review_r04")
OUT_DIR = os.path.join(REV_DIR, "renders")
os.makedirs(OUT_DIR, exist_ok=True)

bpy.ops.wm.open_mainfile(filepath=os.path.abspath(ASSET))
sc = bpy.context.scene
col = bpy.data.collections.get("Asset_massing_st_thomas_aquinas_5535390")
objs = list(col.all_objects) if col else []

# --- True-2D Coplanar Z-fighting Check ---
def poly_area_2d(pts):
    if len(pts) < 3:
        return 0.0
    a = 0.0
    for i in range(len(pts)):
        x1, y1 = pts[i]
        x2, y2 = pts[(i + 1) % len(pts)]
        a += x1 * y2 - x2 * y1
    return 0.5 * abs(a)

def clip_poly_2d(subject, clip):
    def inside(p, a, b):
        return (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0]) >= -1e-9
    def intersect(p1, p2, a, b):
        dcx, dcy = a[0] - b[0], a[1] - b[1]
        dpx, dpy = p1[0] - p2[0], p1[1] - p2[1]
        n1 = a[0] * b[1] - a[1] * b[0]
        n2 = p1[0] * p2[1] - p1[1] * p2[0]
        denom = dcx * dpy - dcy * dpx
        if abs(denom) < 1e-12:
            return p2
        return ((n1 * dpx - n2 * dcx) / denom, (n1 * dpy - n2 * dcy) / denom)
    # ensure clip is CCW
    s = 0.0
    for i in range(len(clip)):
        x1, y1 = clip[i]
        x2, y2 = clip[(i + 1) % len(clip)]
        s += x1 * y2 - x2 * y1
    if s < 0:
        clip = list(reversed(clip))
    output = list(subject)
    for i in range(len(clip)):
        if not output:
            return []
        a = clip[i]
        b = clip[(i + 1) % len(clip)]
        inp = output
        output = []
        S = inp[-1]
        for E in inp:
            if inside(E, a, b):
                if not inside(S, a, b):
                    output.append(intersect(S, E, a, b))
                output.append(E)
            elif inside(S, a, b):
                output.append(intersect(S, E, a, b))
            S = E
    return output

def check_coplanar():
    buckets = defaultdict(list)
    dg = bpy.context.evaluated_depsgraph_get()
    for o in objs:
        if o.type != 'MESH':
            continue
        oe = o.evaluated_get(dg)
        me = oe.to_mesh()
        mw = oe.matrix_world
        mats = [m.name if m else "NONE" for m in o.data.materials]
        verts = [mw @ v.co for v in me.vertices]
        for p in me.polygons:
            if p.area < 1e-4 or len(p.vertices) < 3:
                continue
            pts3 = [verts[vi] for vi in p.vertices]
            n = (pts3[1] - pts3[0]).cross(pts3[2] - pts3[0])
            nl = n.length
            if nl < 1e-9:
                continue
            n /= nl
            # canonical normal direction for bucketing
            sign = 1.0
            if (n.x < -1e-4) or (abs(n.x) <= 1e-4 and n.y < -1e-4) or (abs(n.x) <= 1e-4 and abs(n.y) <= 1e-4 and n.z < 0):
                cn = -n
                sign = -1.0
            else:
                cn = n
            d = cn.dot(pts3[0])
            key = (round(cn.x, 2), round(cn.y, 2), round(cn.z, 2), round(d * 250.0))
            mat_name = mats[p.material_index] if p.material_index < len(mats) else "NONE"
            mnx = min(v.x for v in pts3); mxx = max(v.x for v in pts3)
            mny = min(v.y for v in pts3); mxy = max(v.y for v in pts3)
            mnz = min(v.z for v in pts3); mxz = max(v.z for v in pts3)
            buckets[key].append((o.name, mat_name, n, sign, d, pts3, (mnx, mxx, mny, mxy, mnz, mxz)))
        oe.to_mesh_clear()

    overlaps = []
    seen_pairs = set()
    for key, faces in buckets.items():
        if len(faces) < 2 or len(faces) > 600:
            continue
        # build 2D basis from first face canonical normal
        cn = Vector((key[0], key[1], key[2]))
        if cn.length < 1e-6:
            continue
        cn.normalize()
        up = Vector((0, 0, 1)) if abs(cn.z) < 0.9 else Vector((1, 0, 0))
        u = cn.cross(up).normalized()
        v = cn.cross(u).normalized()
        nfaces = len(faces)
        for i in range(nfaces):
            o1, m1, n1, s1, d1, pts1, bb1 = faces[i]
            for j in range(i + 1, nfaces):
                o2, m2, n2, s2, d2, pts2, bb2 = faces[j]
                if abs(d1 - d2) > 0.0015:
                    continue
                if abs(n1.dot(n2)) < 0.999:
                    continue
                # AABB overlap
                if bb1[1] < bb2[0] + 1e-4 or bb2[1] < bb1[0] + 1e-4:
                    continue
                if bb1[3] < bb2[2] + 1e-4 or bb2[3] < bb1[2] + 1e-4:
                    continue
                if bb1[5] < bb2[4] + 1e-4 or bb2[5] < bb1[4] + 1e-4:
                    continue
                # same-facing Z-fighting is the main risk (back-to-back opposing faces are normal adjacent walls/slabs)
                same_facing = (n1.dot(n2) > 0.999)
                if not same_facing:
                    continue
                p2d_1 = [(p.dot(u), p.dot(v)) for p in pts1]
                p2d_2 = [(p.dot(u), p.dot(v)) for p in pts2]
                # only convex polygons cleanly clip; skip non-convex ngons > 4 if needed, handle quads/tris
                if len(p2d_1) <= 8 and len(p2d_2) <= 8:
                    clipped = clip_poly_2d(p2d_1, p2d_2)
                    area = poly_area_2d(clipped)
                    if area > 0.005:
                        pair_id = (min(o1, o2), max(o1, o2), min(m1, m2), max(m1, m2), round(d1, 3))
                        if pair_id not in seen_pairs:
                            seen_pairs.add(pair_id)
                            ctr = sum(pts1, Vector()) / len(pts1)
                            overlaps.append({
                                "obj1": o1, "mat1": m1,
                                "obj2": o2, "mat2": m2,
                                "same_material": (m1 == m2),
                                "area_m2": round(area, 4),
                                "delta_d_m": round(abs(d1 - d2), 5),
                                "normal": [round(n1.x, 3), round(n1.y, 3), round(n1.z, 3)],
                                "sample_center": [round(ctr.x, 2), round(ctr.y, 2), round(ctr.z, 2)]
                            })
    overlaps.sort(key=lambda x: x["area_m2"], reverse=True)
    return overlaps

overlaps = check_coplanar()
diff_mat_overlaps = [x for x in overlaps if not x["same_material"]]
coplanar_report = {
    "total_same_facing_coplanar_overlaps": len(overlaps),
    "different_material_overlaps": len(diff_mat_overlaps),
    "top_different_material": diff_mat_overlaps[:25],
    "top_same_material": [x for x in overlaps if x["same_material"]][:25],
}
with open(os.path.join(REV_DIR, "coplanar_check.json"), "w") as f:
    json.dump(coplanar_report, f, indent=2)
print("COPLANAR CHECK:", json.dumps({
    "total": len(overlaps),
    "diff_mat": len(diff_mat_overlaps),
    "top_diff": diff_mat_overlaps[:5]
}, indent=2))

# --- Render Remaining Views ---
def setup_world(sc, elev=34.0, rot=35.0, strength=0.16):
    w = bpy.data.worlds.new("VR_STTOM_W")
    w.use_nodes = True
    nt = w.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    sky = nt.nodes.new("ShaderNodeTexSky")
    sky.sky_type = "MULTIPLE_SCATTERING"
    sky.sun_disc = True
    sky.sun_elevation = math.radians(elev)
    sky.sun_rotation = math.radians(rot)
    sky.air_density = 1.0
    bg.inputs["Strength"].default_value = strength
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])
    sc.world = w

def setup_scene(sc, rx=860, ry=620, samples=12):
    sc.render.engine = 'CYCLES'
    sc.cycles.device = 'CPU'
    sc.cycles.samples = samples
    sc.cycles.use_adaptive_sampling = True
    sc.cycles.adaptive_threshold = 0.03
    sc.cycles.use_denoising = True
    try:
        sc.cycles.denoiser = 'OPENIMAGEDENOISE'
    except Exception:
        pass
    sc.cycles.max_bounces = 6
    sc.cycles.diffuse_bounces = 3
    sc.cycles.glossy_bounces = 2
    sc.cycles.transmission_bounces = 4
    sc.cycles.transparent_max_bounces = 6
    sc.render.resolution_x = rx
    sc.render.resolution_y = ry
    sc.render.resolution_percentage = 100
    sc.render.image_settings.file_format = 'PNG'
    sc.view_settings.view_transform = 'AgX'
    sc.view_settings.look = 'None'
    sc.view_settings.exposure = 0.0
    bpy.ops.mesh.primitive_plane_add(size=220.0, location=(1.5, -1.0, -0.02))
    g = bpy.context.active_object
    g.name = "VR_STTOM_Ground"
    gm = bpy.data.materials.new("VR_STTOM_GM")
    gm.use_nodes = True
    gm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.31, 0.33, 0.28, 1.0)
    gm.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.88
    g.data.materials.append(gm)

def add_cam(sc, loc, tgt, lens=28, ortho=None, clip_start=0.05):
    for o in list(sc.collection.objects):
        if o.type == 'CAMERA':
            bpy.data.objects.remove(o, do_unlink=True)
    cd = bpy.data.cameras.new("VR_STTOM_Cam")
    cd.lens = lens
    cd.clip_start = clip_start
    cd.clip_end = 500.0
    if ortho:
        cd.type = 'ORTHO'
        cd.ortho_scale = ortho
    co = bpy.data.objects.new("VR_STTOM_Cam", cd)
    sc.collection.objects.link(co)
    co.location = Vector(loc)
    co.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    sc.camera = co
    return co

setup_scene(sc, rx=860, ry=620, samples=12)
setup_world(sc, elev=30.0, rot=240.0, strength=0.11)

int_views = [
    ("int_06_newman_hall", (-11.8, -30.5, 1.75), (3.8, -23.2, 1.50), 22.0, 0.18),
    ("int_07_library_study", (7.2, -31.8, 1.70), (14.2, -25.8, 1.35), 22.0, 0.18),
    ("int_08_l1_restroom", (12.8, -22.2, 1.65), (8.2, -22.4, 1.25), 22.0, 0.18),
    ("int_09_l2_classroom", (-13.2, -31.8, 5.45), (-7.2, -26.4, 5.15), 22.0, 0.18),
    ("int_10_south_stairwell", (-11.0, -22.6, 5.55), (-13.0, -17.5, 3.30), 22.0, 0.20),
    ("int_11_l2_conference", (14.2, -32.2, 5.45), (7.0, -27.2, 5.05), 22.0, 0.18),
]
for nm, loc, tgt, lens, exp in int_views:
    sc.view_settings.exposure = exp
    add_cam(sc, loc, tgt, lens=lens)
    sc.render.filepath = os.path.join(OUT_DIR, nm + ".png")
    bpy.ops.render.render(write_still=True)
    print("RENDERED:", nm)

cuts = [
    ("plan_01_level1_all", (0.0, 0.0, 2.65), (0.0, 0.0, 1.0), (1.6, -1.0, 62.0), (1.6, -1.0, 0.0), 72.0, 820, 960),
    ("plan_02_level2_south", (0.0, 0.0, 6.60), (0.0, 0.0, 1.0), (1.6, -24.2, 52.0), (1.6, -24.2, 4.0), 42.0, 860, 680),
    ("plan_03_section_ew", (0.0, 11.35, 0.0), (0.0, -1.0, 0.0), (1.5, -26.0, 7.6), (1.5, 11.35, 7.6), 48.0, 960, 560),
]
for nm, pco, pno, loc, tgt, ortho, rx, ry in cuts:
    bpy.ops.wm.open_mainfile(filepath=os.path.abspath(ASSET))
    sc = bpy.context.scene
    col = bpy.data.collections["Asset_massing_st_thomas_aquinas_5535390"]
    for o in list(col.all_objects):
        if o.type == 'MESH':
            bm = bmesh.new()
            bm.from_mesh(o.data)
            mw = o.matrix_world
            mw_inv = mw.inverted()
            bmesh.ops.transform(bm, matrix=mw, verts=bm.verts)
            geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
            if geom:
                bmesh.ops.bisect_plane(bm, geom=geom, plane_co=Vector(pco), plane_no=Vector(pno), clear_outer=True, clear_inner=False)
            bmesh.ops.transform(bm, matrix=mw_inv, verts=bm.verts)
            bm.to_mesh(o.data)
            bm.free()
            o.data.update()
        elif o.type == 'FONT':
            o.hide_render = True
    setup_scene(sc, rx=rx, ry=ry, samples=10)
    setup_world(sc, elev=55.0, rot=145.0, strength=0.14)
    sc.view_settings.exposure = 0.10
    add_cam(sc, loc, tgt, ortho=ortho)
    sc.render.filepath = os.path.join(OUT_DIR, nm + ".png")
    bpy.ops.render.render(write_still=True)
    print("RENDERED:", nm)

print("REMAINING STTOM r04 RENDERS + COPLANAR CHECK COMPLETE!")
