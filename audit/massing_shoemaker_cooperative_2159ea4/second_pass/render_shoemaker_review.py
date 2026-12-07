"""
Review, Reopen Verification, True-2D SAT Coplanar Audit, Physical Nishita Daylight Exterior,
100%-Native Interior & Cutaway Floor-Plan Renderer for Shoemaker Cooperative House
(massing_shoemaker_cooperative_2159ea4, GIS FID 800).

Usage:
  blender --background --threads 2 --python audit/massing_shoemaker_cooperative_2159ea4/second_pass/render_shoemaker_review.py < /dev/null -- r02 14 [--audit-only] [--only=name1,name2]
"""

import bpy
import bmesh
import os
import sys
import json
import math
import hashlib
from collections import defaultdict
from mathutils import Vector

BLEND_REL = os.path.join("modular", "buildings", "massing_shoemaker_cooperative_2159ea4.blend")
COL_NAME = "Asset_massing_shoemaker_cooperative_2159ea4"
ROOT_NAME = "AssetRoot_massing_shoemaker_cooperative_2159ea4"

CX = 346.4000
CY = -50.1382
THETA = math.radians(38.5604)
UX, UY = math.cos(THETA), math.sin(THETA)
VX, VY = -UY, UX


def uvz(u, v, z):
    return Vector((CX + u * UX + v * VX, CY + u * UY + v * VY, z))


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for ch in iter(lambda: f.read(1 << 20), b""):
            h.update(ch)
    return h.hexdigest()


# =============================================================================
# True-2D SAT Different-Material Coplanar Overlap Audit (matches verifier gate)
# =============================================================================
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


def run_coplanar_sat_audit(objs, dg):
    buckets = defaultdict(list)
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
            if (n.x < -1e-4) or (abs(n.x) <= 1e-4 and n.y < -1e-4) or (abs(n.x) <= 1e-4 and abs(n.y) <= 1e-4 and n.z < 0):
                cn = -n
            else:
                cn = n
            d = cn.dot(pts3[0])
            key = (round(cn.x, 2), round(cn.y, 2), round(cn.z, 2), round(d * 200.0))
            mat_name = mats[p.material_index] if p.material_index < len(mats) else "NONE"
            mnx = min(v.x for v in pts3); mxx = max(v.x for v in pts3)
            mny = min(v.y for v in pts3); mxy = max(v.y for v in pts3)
            mnz = min(v.z for v in pts3); mxz = max(v.z for v in pts3)
            buckets[key].append((o.name, mat_name, n, d, pts3, (mnx, mxx, mny, mxy, mnz, mxz)))
        oe.to_mesh_clear()

    overlaps = []
    for key, faces in buckets.items():
        if len(faces) < 2 or len(faces) > 1200:
            continue
        cn = Vector((key[0], key[1], key[2]))
        if cn.length < 1e-6:
            continue
        cn.normalize()
        up = Vector((0, 0, 1)) if abs(cn.z) < 0.9 else Vector((1, 0, 0))
        u = cn.cross(up).normalized()
        v = cn.cross(u).normalized()
        nf = len(faces)
        for i in range(nf):
            o1, m1, n1, d1, pts1, bb1 = faces[i]
            for j in range(i + 1, nf):
                o2, m2, n2, d2, pts2, bb2 = faces[j]
                if m1 == m2:
                    continue
                if abs(d1 - d2) > 0.002:
                    continue
                if n1.dot(n2) < 0.999:
                    continue
                if bb1[1] < bb2[0] + 1e-4 or bb2[1] < bb1[0] + 1e-4:
                    continue
                if bb1[3] < bb2[2] + 1e-4 or bb2[3] < bb1[2] + 1e-4:
                    continue
                if bb1[5] < bb2[4] + 1e-4 or bb2[5] < bb1[4] + 1e-4:
                    continue
                if len(pts1) <= 8 and len(pts2) <= 8:
                    p1 = [(p.dot(u), p.dot(v)) for p in pts1]
                    p2 = [(p.dot(u), p.dot(v)) for p in pts2]
                    area = poly_area_2d(clip_poly_2d(p1, p2))
                    if area > 0.002:
                        ctr = sum(pts1, Vector()) / len(pts1)
                        # Also convert center back to local (u, v, z) for instant diagnosis!
                        dx, dy = ctr.x - CX, ctr.y - CY
                        lu = dx * UX + dy * UY
                        lv = dx * VX + dy * VY
                        overlaps.append({
                            "obj1": o1, "mat1": m1,
                            "obj2": o2, "mat2": m2,
                            "area_m2": round(area, 4),
                            "delta_d_m": round(abs(d1 - d2), 5),
                            "normal": [round(n1.x, 3), round(n1.y, 3), round(n1.z, 3)],
                            "center_world": [round(ctr.x, 2), round(ctr.y, 2), round(ctr.z, 2)],
                            "center_uvz": [round(lu, 3), round(lv, 3), round(ctr.z, 3)],
                            "ground_z0": (abs(n1.z) > 0.99 and abs(ctr.z) < 0.05),
                        })
    overlaps.sort(key=lambda x: x["area_m2"], reverse=True)
    return overlaps


def setup_cycles(sc, rx=960, ry=600, samples=14, exposure=0.0):
    sc.render.engine = 'CYCLES'
    sc.cycles.device = 'CPU'
    sc.cycles.samples = samples
    sc.cycles.use_adaptive_sampling = True
    sc.cycles.adaptive_threshold = 0.045
    sc.cycles.use_light_tree = True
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
    sc.view_settings.exposure = exposure


def set_nishita_sky(sc, elev=36.0, rot=140.0, strength=0.16):
    """Exact physical Cycles Nishita daylight sky matching independent verification rig."""
    w = sc.world or bpy.data.worlds.new("SOSH_RevWorld")
    sc.world = w
    w.use_nodes = True
    nt = w.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    sky = nt.nodes.new("ShaderNodeTexSky")
    try:
        sky.sky_type = "MULTIPLE_SCATTERING"
    except Exception:
        sky.sky_type = "NISHITA"
    sky.sun_disc = True
    sky.sun_elevation = math.radians(elev)
    sky.sun_rotation = math.radians(rot)
    sky.air_density = 1.0
    bg.inputs["Strength"].default_value = strength
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])


def set_flat_world(sc, color, strength):
    w = sc.world or bpy.data.worlds.new("SOSH_RevWorld")
    sc.world = w
    w.use_nodes = True
    nt = w.node_tree
    nt.nodes.clear()
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Color"].default_value = (*color, 1.0)
    bg.inputs["Strength"].default_value = strength
    out = nt.nodes.new("ShaderNodeOutputWorld")
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])


def add_cam(sc, loc, target, lens=28, ortho=None):
    for o in list(sc.collection.objects):
        if o.type == 'CAMERA':
            bpy.data.objects.remove(o, do_unlink=True)
    cd = bpy.data.cameras.new("SOSH_RevCam")
    cd.lens = lens
    cd.clip_start = 0.05
    cd.clip_end = 2000.0
    if ortho:
        cd.type = 'ORTHO'
        cd.ortho_scale = ortho
    co = bpy.data.objects.new("SOSH_RevCam", cd)
    sc.collection.objects.link(co)
    co.location = loc
    d = Vector(target) - Vector(loc)
    co.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    sc.camera = co
    return co


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    rev = argv[0] if argv else "r02"
    samples = int(argv[1]) if len(argv) > 1 and argv[1].isdigit() else 14
    audit_only = "--audit-only" in argv
    only_set = None
    for a in argv:
        if a.startswith("--only="):
            only_set = set(x.strip() for x in a.split("=", 1)[1].split(",") if x.strip())

    blend_abs = os.path.abspath(BLEND_REL)
    rev_dir = os.path.abspath(os.path.join("audit", "massing_shoemaker_cooperative_2159ea4", "second_pass", f"revision_{rev}"))
    ext_dir = os.path.join(rev_dir, "renders")
    int_dir = os.path.join(rev_dir, "renders_interior")
    os.makedirs(ext_dir, exist_ok=True)
    os.makedirs(int_dir, exist_ok=True)

    digest = sha256(blend_abs)
    bpy.ops.wm.open_mainfile(filepath=blend_abs)
    sc = bpy.context.scene
    col = bpy.data.collections.get(COL_NAME)
    assert col is not None, f"Missing collection {COL_NAME}"
    objs = list(col.all_objects)
    root = bpy.data.objects.get(ROOT_NAME)
    dg = bpy.context.evaluated_depsgraph_get()

    mn = Vector((1e9, 1e9, 1e9))
    mx = Vector((-1e9, -1e9, -1e9))
    materialless = []
    bad_lights = []
    for o in objs:
        if o.type == 'MESH':
            if not o.data.materials:
                materialless.append(o.name)
            for c in o.bound_box:
                wc = o.matrix_world @ Vector(c)
                mn = Vector((min(mn.x, wc.x), min(mn.y, wc.y), min(mn.z, wc.z)))
                mx = Vector((max(mx.x, wc.x), max(mx.y, wc.y), max(mx.z, wc.z)))
        elif o.type == 'LIGHT':
            if o.visible_camera or o.visible_glossy or o.visible_transmission:
                bad_lights.append(o.name)

    ext_imgs = [img.name for img in bpy.data.images if not img.packed_file and img.filepath]
    packed_imgs = [img.name for img in bpy.data.images if img.packed_file]
    ext_libs = [l.filepath for l in bpy.data.libraries]
    ext_fonts = [f.filepath for f in bpy.data.fonts if f.filepath and f.filepath != "<builtin>" and not f.packed_file]
    leaked = [o.name for o in bpy.data.objects if o not in objs]

    overlaps = run_coplanar_sat_audit(objs, dg)
    non_ground = [x for x in overlaps if not x["ground_z0"]]
    by_pair = defaultdict(int)
    for x in non_ground:
        k = f"{min(x['mat1'], x['mat2'])} <-> {max(x['mat1'], x['mat2'])}"
        by_pair[k] += 1

    sat_report = {
        "total_diff_mat_overlaps": len(overlaps),
        "non_ground_diff_mat_overlaps": len(non_ground),
        "counts_by_material_pair": dict(sorted(by_pair.items(), key=lambda kv: -kv[1])),
        "top_non_ground": non_ground[:40],
    }
    with open(os.path.join(rev_dir, "coplanar_sat_audit.json"), "w") as f:
        json.dump(sat_report, f, indent=2)

    report = {
        "building_id": "massing_shoemaker_cooperative_2159ea4",
        "revision": rev,
        "asset_path": "modular/buildings/massing_shoemaker_cooperative_2159ea4.blend",
        "asset_sha256": digest,
        "scene": sc.name,
        "collection": COL_NAME,
        "root_identity": (root is not None and tuple(round(v, 4) for v in root.location) == (0.0, 0.0, 0.0)),
        "object_count": len(objs),
        "mesh_count": sum(1 for o in objs if o.type == 'MESH'),
        "light_count": sum(1 for o in objs if o.type == 'LIGHT'),
        "bad_visible_lights": bad_lights,
        "leaked_objects_outside_collection": leaked,
        "material_count": len(bpy.data.materials),
        "materialless_meshes": materialless,
        "packed_images": packed_imgs,
        "unpacked_external_images": ext_imgs,
        "external_libraries": ext_libs,
        "external_fonts": ext_fonts,
        "non_ground_diff_mat_coplanar_overlaps": len(non_ground),
        "bounds_min_m": [round(v, 4) for v in mn],
        "bounds_max_m": [round(v, 4) for v in mx],
        "size_m": [round(v, 4) for v in (mx - mn)],
        "blender_version": bpy.app.version_string,
    }
    with open(os.path.join(rev_dir, "reopen_verification.json"), "w") as f:
        json.dump(report, f, indent=2)
    print("REOPEN REPORT:", json.dumps(report, indent=2))
    print("SAT OVERLAPS:", len(non_ground), sat_report["counts_by_material_pair"])
    if audit_only:
        return

    # Exterior-only lawn skirt at Z=-0.02 (exact 10-vertex footprint cutout: NEVER blocks basement!)
    bm_g = bmesh.new()

    def add_ground_rect(u0, u1, v0, v1, z=-0.02):
        vs = [bm_g.verts.new(uvz(u, v, z)) for (u, v) in ((u0, v0), (u1, v0), (u1, v1), (u0, v1))]
        bm_g.faces.new(vs)

    add_ground_rect(-200.0, 200.0, 14.18, 200.0)
    add_ground_rect(-200.0, 200.0, -200.0, -8.90)
    add_ground_rect(8.67, 200.0, -8.90, 14.18)
    add_ground_rect(-200.0, -8.36, -8.90, 14.18)
    add_ground_rect(7.52, 8.67, -8.90, 3.05)
    add_ground_rect(-8.36, -4.00, -2.92, 14.18)
    add_ground_rect(-8.36, -3.84, -8.90, -5.41)
    me_g = bpy.data.meshes.new("SOSH_RevGroundMesh")
    bm_g.to_mesh(me_g)
    bm_g.free()
    g = bpy.data.objects.new("SOSH_RevGround", me_g)
    sc.collection.objects.link(g)
    gm = bpy.data.materials.new("SOSH_RevGroundMat")
    gm.use_nodes = True
    gm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.24, 0.29, 0.22, 1.0)
    gm.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.90
    g.data.materials.append(gm)

    # 1. Physical Nishita Daylight Exterior Review Set (exact verifier lighting calibration!)
    setup_cycles(sc, rx=960, ry=620, samples=samples, exposure=0.0)
    ext_views = {
        "matched_nw_hero_color": (uvz(12.5, 29.5, 2.5), uvz(2.8, 12.0, 4.4), 30, 36.0, 140.0),
        "ext_nw_elevation": (uvz(2.3, 34.0, 4.4), uvz(2.3, 14.0, 4.4), 34, 38.0, 148.0),
        "ext_ne_full_elevation": (uvz(34.0, 2.5, 4.8), uvz(7.8, 2.5, 4.4), 30, 36.0, 115.0),
        "matched_ne_portal_steps": (uvz(17.5, 1.0, 2.3), uvz(7.5, 1.4, 2.7), 32, 36.0, 118.0),
        "matched_sign_closeup": (uvz(6.2, 20.6, 1.42), uvz(5.2, 16.5, 1.38), 36, 36.0, 145.0),
        "matched_sw_parking_wing": (uvz(-22.5, -3.5, 4.5), uvz(-2.5, 1.5, 4.0), 28, 38.0, -55.0),
        "matched_se_rear_oblique": (uvz(16.0, -24.0, 4.8), uvz(1.8, -4.0, 4.5), 28, 36.0, 25.0),
        "ext_roof_aerial": (uvz(20.0, 24.0, 28.0), uvz(1.5, 2.0, 4.5), 32, 38.0, 125.0),
    }
    for nm, (loc, tgt, lens, elev, srot) in ext_views.items():
        if only_set is not None and nm not in only_set:
            continue
        set_nishita_sky(sc, elev=elev, rot=srot, strength=0.16)
        add_cam(sc, loc, tgt, lens=lens)
        sc.render.filepath = os.path.join(ext_dir, nm + ".png")
        bpy.ops.render.render(write_still=True)
        print("Rendered exterior:", nm)

    # 2. 100%-Native Eye-Level Interior Perspectives + Stairwell/Bath Probes (ZERO fake helper lights!)
    set_nishita_sky(sc, elev=34.0, rot=125.0, strength=0.14)
    setup_cycles(sc, rx=960, ry=620, samples=samples, exposure=0.12)
    int_views = {
        "int_1f_foyer": (uvz(5.2, 1.7, 2.15), uvz(5.2, -1.95, 2.00), 28),
        "int_1f_bum_room": (uvz(5.8, 9.6, 2.25), uvz(-1.5, 11.7, 1.90), 20),
        "int_1f_bum_neon": (uvz(-1.0, 9.8, 2.25), uvz(4.6, 13.6, 2.05), 22),
        "int_1f_living_arches": (uvz(7.4, 3.8, 2.25), uvz(4.6, 9.6, 2.05), 22),
        "int_basement_dining": (uvz(7.4, 4.0, -0.55), uvz(3.6, 11.2, -0.95), 22),
        "int_basement_kitchen": (uvz(0.6, 4.0, -0.55), uvz(-2.2, 11.2, -0.85), 22),
        "int_1f_study": (uvz(1.2, 2.4, 2.25), uvz(-2.0, 7.8, 1.85), 22),
        "int_2f_bedroom": (uvz(1.3, 13.2, 5.45), uvz(-2.8, 9.6, 4.95), 22),
        "int_2f_corner_balcony": (uvz(7.6, 9.9, 5.45), uvz(8.0, 14.0, 5.10), 22),
        "probe_1f_stairwell": (uvz(2.2, -3.5, 2.30), uvz(0.8, 0.2, 1.60), 20),
        "probe_1f_bath": (uvz(-1.2, -1.8, 2.15), uvz(-3.2, 1.5, 1.65), 20),
        "probe_2f_bath": (uvz(-1.2, -1.8, 5.35), uvz(-3.2, 1.5, 4.85), 20),
    }
    for nm, (loc, tgt, lens) in int_views.items():
        if only_set is not None and nm not in only_set:
            continue
        add_cam(sc, loc, tgt, lens=lens)
        sc.render.filepath = os.path.join(int_dir, nm + ".png")
        bpy.ops.render.render(write_still=True)
        print("Rendered interior eye-level:", nm)

    # 3. Crisp Orthographic Cutaway Floor Plans (Basement, Floor 1, Floor 2)
    setup_cycles(sc, rx=860, ry=960, samples=max(10, samples // 2), exposure=0.25)
    set_flat_world(sc, (0.86, 0.88, 0.91), 0.90)
    sun_d = bpy.data.lights.new("SOSH_CutSun", 'SUN')
    sun_d.energy = 1.6
    sun_d.angle = math.radians(2.0)
    sun = bpy.data.objects.new("SOSH_CutSun", sun_d)
    sc.collection.objects.link(sun)
    sun.rotation_euler = (math.radians(20), 0.0, math.radians(25))

    def set_col_hide(cname, hide):
        c = bpy.data.collections.get(cname)
        if c:
            c.hide_render = hide
            for o in list(c.all_objects):
                if o is not None:
                    o.hide_render = hide

    cutaways = [
        ("cutaway_floor2", 6.45, ["SOSH_Roof"], ["SOSH_Ceiling_Floor2"]),
        ("cutaway_floor1", 3.35, ["SOSH_Roof", "SOSH_Interior_Floor2"], []),
        ("cutaway_basement", 0.25, ["SOSH_Roof", "SOSH_Interior_Floor2", "SOSH_Interior_Floor1"], []),
    ]
    for nm, z_cut, hide_cols, hide_objs in cutaways:
        if only_set is not None and nm not in only_set:
            continue
        for cn in ("SOSH_Roof", "SOSH_Interior_Floor2", "SOSH_Interior_Floor1", "SOSH_Interior_Basement"):
            set_col_hide(cn, cn in hide_cols)
        for on in ("SOSH_Ceiling_Floor2",):
            ob = bpy.data.objects.get(on)
            if ob:
                ob.hide_render = (on in hide_objs)
        cam = add_cam(sc, uvz(1.5, 2.5, 48.0), uvz(1.5, 2.5, 0.0), ortho=31.0)
        cam.data.clip_start = 48.0 - z_cut
        cam.data.clip_end = 80.0
        sc.render.filepath = os.path.join(int_dir, nm + ".png")
        bpy.ops.render.render(write_still=True)
        print("Rendered cutaway:", nm)


if __name__ == "__main__":
    main()
