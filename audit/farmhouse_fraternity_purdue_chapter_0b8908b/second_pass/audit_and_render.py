"""Strict Reopened Hygiene, 2D-Clipped SAT Coplanar, Blocked-Glazing Audit & Cycles Renderer
for FarmHouse Fraternity, Purdue Chapter (massing_farmhouse_fraternity_purdue_chapter_0b8908b).
"""
import argparse
import hashlib
import json
import math
import os
import sys
import bmesh
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

BUILDING_ID = "massing_farmhouse_fraternity_purdue_chapter_0b8908b"
SCENE_NAME = f"Building_{BUILDING_ID}"
COLL_NAME = f"Asset_{BUILDING_ID}"
ASSET_PATH = f"modular/buildings/{BUILDING_ID}.blend"

ORIG_X, ORIG_Y = -492.66, -319.39
THETA = math.radians(0.55)
COS_T, SIN_T = math.cos(THETA), math.sin(THETA)


def to_world(u: float, v: float, z: float) -> Vector:
    return Vector((ORIG_X + u * COS_T - v * SIN_T, ORIG_Y + u * SIN_T + v * COS_T, z))


def _poly_area_2d(poly):
    if len(poly) < 3:
        return 0.0
    return 0.5 * abs(sum(poly[i][0] * poly[(i + 1) % len(poly)][1] -
                         poly[(i + 1) % len(poly)][0] * poly[i][1] for i in range(len(poly))))


def _clip_poly_2d(subject, clip):
    def inside(p, cp1, cp2):
        return (cp2[0] - cp1[0]) * (p[1] - cp1[1]) - (cp2[1] - cp1[1]) * (p[0] - cp1[0]) >= -1e-9

    def inter(s, e, cp1, cp2):
        dc = (cp1[0] - cp2[0], cp1[1] - cp2[1])
        dp = (s[0] - e[0], s[1] - e[1])
        n1 = cp1[0] * cp2[1] - cp1[1] * cp2[0]
        n2 = s[0] * e[1] - s[1] * e[0]
        den = dc[0] * dp[1] - dc[1] * dp[0]
        if abs(den) < 1e-12:
            return e
        return ((n1 * dp[0] - n2 * dc[0]) / den, (n1 * dp[1] - n2 * dc[1]) / den)

    # Ensure clip polygon is CCW
    sa = sum(clip[i][0] * clip[(i + 1) % len(clip)][1] - clip[(i + 1) % len(clip)][0] * clip[i][1] for i in range(len(clip)))
    cpoly = list(clip) if sa >= 0 else list(reversed(clip))
    out = list(subject)
    for i in range(len(cpoly)):
        cp1, cp2 = cpoly[i], cpoly[(i + 1) % len(cpoly)]
        inp = out
        out = []
        if not inp:
            break
        s = inp[-1]
        for e in inp:
            if inside(e, cp1, cp2):
                if not inside(s, cp1, cp2):
                    out.append(inter(s, e, cp1, cp2))
                out.append(e)
            elif inside(s, cp1, cp2):
                out.append(inter(s, e, cp1, cp2))
            s = e
    return out


def run_audit(out_dir: str):
    abspath = os.path.abspath(ASSET_PATH)
    sha = hashlib.sha256(open(abspath, "rb").read()).hexdigest()
    bpy.ops.wm.open_mainfile(filepath=abspath)

    coll = bpy.data.collections.get(COLL_NAME)
    coll_objs = list(coll.all_objects) if coll else []
    coll_set = set(coll_objs)
    leaked = [o.name for o in bpy.data.objects if o not in coll_set]
    cameras = [o.name for o in bpy.data.objects if o.type == "CAMERA"]
    lights = [o for o in coll_objs if o.type == "LIGHT"]
    bad_lights = [o.name for o in lights if o.visible_camera or o.visible_glossy or o.visible_transmission]

    # Collect world-space faces for SAT & glazing checks
    faces = []
    glass_faces = []
    mn = [1e9, 1e9, 1e9]
    mx = [-1e9, -1e9, -1e9]
    for o in coll_objs:
        if o.type != "MESH":
            continue
        mw = o.matrix_world
        nm = mw.to_3x3().inverted_safe().transposed()
        me = o.data
        wvs = [mw @ v.co for v in me.vertices]
        for p in wvs:
            for k in range(3):
                mn[k] = min(mn[k], p[k])
                mx[k] = max(mx[k], p[k])
        for poly in me.polygons:
            if poly.area < 1e-6:
                continue
            mname = me.materials[poly.material_index].name if poly.material_index < len(me.materials) and me.materials[poly.material_index] else "NONE"
            ws = [wvs[vi] for vi in poly.vertices]
            n = (nm @ poly.normal).normalized()
            c = mw @ poly.center
            bb_min = [min(p[k] for p in ws) for k in range(3)]
            bb_max = [max(p[k] for p in ws) for k in range(3)]
            rec = (o.name, mname, n, c, ws, bb_min, bb_max)
            faces.append(rec)
            if "glass_ext" in mname.lower():
                glass_faces.append(rec)

    # Spatial plane-bucketed exact 2D-clipped SAT coplanar check (<= 5.0 mm!)
    # Group faces by quantized normal direction (orientation-agnostic) & plane offset d
    buckets = {}
    for idx, (oname, mname, n, c, ws, bmin, bmax) in enumerate(faces):
        # Canonicalize normal sign so anti-parallel faces land in same bucket
        nx, ny, nz = n.x, n.y, n.z
        if nx < -1e-4 or (abs(nx) <= 1e-4 and ny < -1e-4) or (abs(nx) <= 1e-4 and abs(ny) <= 1e-4 and nz < 0):
            cn = Vector((-nx, -ny, -nz))
        else:
            cn = Vector((nx, ny, nz))
        qn = (round(cn.x, 2), round(cn.y, 2), round(cn.z, 2))
        d = cn.dot(c)
        bd = int(math.floor(d / 0.010))
        for off in (-1, 0, 1):
            buckets.setdefault((qn, bd + off), []).append((idx, cn, d))

    seen_pairs = set()
    diff_overlaps = []
    same_overlaps = []
    for key, items in buckets.items():
        if len(items) < 2:
            continue
        # Sort by bb_min[0] for fast sweep-line pruning
        items.sort(key=lambda it: faces[it[0]][5][0])
        for i in range(len(items)):
            ia, cna, da = items[i]
            oa, ma, na, ca, wsa, bmina, bmaxa = faces[ia]
            for j in range(i + 1, len(items)):
                ib, cnb, db = items[j]
                ob, mb, nb, cb, wsb, bminb, bmaxb = faces[ib]
                if bminb[0] > bmaxa[0] + 0.007:
                    break
                if (bminb[1] > bmaxa[1] + 0.007 or bmaxb[1] < bmina[1] - 0.007 or
                        bminb[2] > bmaxa[2] + 0.007 or bmaxb[2] < bmina[2] - 0.007):
                    continue
                pair = (ia, ib) if ia < ib else (ib, ia)
                if pair in seen_pairs:
                    continue
                seen_pairs.add(pair)
                if na.dot(nb) < 0.996:
                    continue
                pdist = abs((cb - ca).dot(na))
                if pdist > 0.0062:
                    continue
                # Project both polygons into 2D tangent plane & clip
                ref = Vector((0, 0, 1)) if abs(na.z) < 0.9 else Vector((1, 0, 0))
                t1 = na.cross(ref).normalized()
                t2 = na.cross(t1).normalized()
                p2a = [((p - ca).dot(t1), (p - ca).dot(t2)) for p in wsa]
                p2b = [((p - ca).dot(t1), (p - ca).dot(t2)) for p in wsb]
                clip = _clip_poly_2d(p2a, p2b)
                area = _poly_area_2d(clip)
                if ma != mb and area >= 0.0005:
                    diff_overlaps.append({
                        "mat_a": ma, "mat_b": mb, "obj_a": oa, "obj_b": ob,
                        "center_a": [round(x, 3) for x in ca],
                        "plane_dist": round(pdist, 5), "area_m2": round(area, 5),
                    })
                elif ma == mb and na.dot(nb) > 0.996 and area >= 0.005:
                    same_overlaps.append({
                        "mat": ma, "obj_a": oa, "obj_b": ob,
                        "center_a": [round(x, 3) for x in ca],
                        "plane_dist": round(pdist, 5), "area_m2": round(area, 5),
                    })

    # 4-Quadrant BVH Blocked Glazing Audit
    bm_solid = bmesh.new()
    for _, mname, _, _, ws, _, _ in faces:
        if "glass" in mname.lower():
            continue
        bvs = [bm_solid.verts.new(p) for p in ws]
        try:
            bm_solid.faces.new(bvs)
        except ValueError:
            pass
    bvh = BVHTree.FromBMesh(bm_solid)
    bm_solid.free()

    blocked = []
    for _, mname, n, c, ws, _, _ in glass_faces:
        if abs(n.z) > 0.8:
            continue
        ref = Vector((0, 0, 1))
        t1 = n.cross(ref).normalized()
        t2 = n.cross(t1).normalized()
        u_vals = [(p - c).dot(t1) for p in ws]
        v_vals = [(p - c).dot(t2) for p in ws]
        hu = 0.5 * (max(u_vals) - min(u_vals))
        hv = 0.5 * (max(v_vals) - min(v_vals))
        if hu < 0.08 or hv < 0.08:
            continue
        blk = 0
        for su in (-0.28, 0.28):
            for sv in (-0.28, 0.28):
                sp = c + t1 * (su * hu) + t2 * (sv * hv)
                hp = bvh.ray_cast(sp + n * 0.03, n, 0.35)
                hm = bvh.ray_cast(sp - n * 0.03, -n, 0.35)
                if hp[0] is not None and hm[0] is not None:
                    blk += 1
        if blk >= 3:
            blocked.append({"center": [round(x, 3) for x in c], "blocked_quads": blk})

    rep = {
        "sha256": sha,
        "scene": bpy.context.scene.name,
        "collection": COLL_NAME,
        "objects_in_collection": len(coll_objs),
        "lights": len(lights),
        "bad_visible_lights": bad_lights,
        "leaked_objects": leaked,
        "cameras": cameras,
        "packed_images": sum(1 for img in bpy.data.images if img.packed_file is not None),
        "external_libs": len(bpy.data.libraries),
        "bounds_world_min": [round(x, 4) for x in mn],
        "bounds_world_max": [round(x, 4) for x in mx],
        "size_m": [round(mx[i] - mn[i], 4) for i in range(3)],
        "total_faces": len(faces),
        "diff_mat_coplanar_overlaps": len(diff_overlaps),
        "same_mat_coplanar_overlaps": len(same_overlaps),
        "diff_samples": diff_overlaps[:20],
        "same_samples": same_overlaps[:20],
        "glass_faces_checked": len(glass_faces),
        "blocked_glass_count": len(blocked),
        "blocked_samples": blocked[:12],
    }
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, "self_audit.json"), "w", encoding="utf-8") as f:
        json.dump(rep, f, indent=2)
    print("SELF_AUDIT:", json.dumps({k: v for k, v in rep.items() if not k.endswith("_samples")}))
    if diff_overlaps:
        print("DIFF_SAMPLES:", json.dumps(diff_overlaps[:12], indent=2))
    if same_overlaps:
        print("SAME_SAMPLES:", json.dumps(same_overlaps[:12], indent=2))
    if blocked:
        print("BLOCKED_GLASS:", json.dumps(blocked[:10], indent=2))


def _setup_cycles(samples: int, w: int = 960, h: int = 640, bg_strength: float = 0.16,
                  sun_elev_deg: float = 38.0, sun_rot_deg: float = 148.0):
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = samples
    scene.cycles.use_denoising = True
    scene.cycles.max_bounces = 8
    scene.cycles.diffuse_bounces = 4
    scene.cycles.glossy_bounces = 4
    scene.cycles.transmission_bounces = 6
    scene.cycles.transparent_max_bounces = 6
    scene.render.resolution_x = w
    scene.render.resolution_y = h
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "None"
    scene.view_settings.exposure = 0.0

    world = bpy.data.worlds.new("AuditWorld")
    scene.world = world
    world.use_nodes = True
    nt = world.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    sky = nt.nodes.new("ShaderNodeTexSky")
    sky.sky_type = "MULTIPLE_SCATTERING"
    sky.sun_disc = True
    sky.sun_elevation = math.radians(sun_elev_deg)
    sky.sun_rotation = math.radians(sun_rot_deg)
    bg.inputs["Strength"].default_value = bg_strength
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])


def _add_ground_plane():
    bpy.ops.mesh.primitive_plane_add(size=180.0, location=to_world(0.0, 0.0, -0.02))
    gp = bpy.context.active_object
    m = bpy.data.materials.new("GroundNeutral")
    m.use_nodes = True
    m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.28, 0.30, 0.25, 1.0)
    m.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.92
    gp.data.materials.append(m)


def _render_cam(loc: Vector, tgt: Vector, out_path: str, lens: float = 28.0, ortho_scale: float | None = None):
    scene = bpy.context.scene
    cam_d = bpy.data.cameras.new("TmpCam")
    if ortho_scale is not None:
        cam_d.type = "ORTHO"
        cam_d.ortho_scale = ortho_scale
    else:
        cam_d.lens = lens
    cam_d.clip_start = 0.05
    cam_d.clip_end = 500.0
    cam_o = bpy.data.objects.new("TmpCam", cam_d)
    scene.collection.objects.link(cam_o)
    cam_o.location = loc
    cam_o.rotation_euler = (tgt - loc).to_track_quat("-Z", "Y").to_euler()
    scene.camera = cam_o
    scene.render.filepath = os.path.abspath(out_path)
    bpy.ops.render.render(write_still=True)
    bpy.data.objects.remove(cam_o, do_unlink=True)
    bpy.data.cameras.remove(cam_d, do_unlink=True)


def render_ext(out_dir: str, samples: int, only: set[str] | None):
    bpy.ops.wm.open_mainfile(filepath=os.path.abspath(ASSET_PATH))
    _setup_cycles(samples, 960, 640, bg_strength=0.16, sun_elev_deg=38.0, sun_rot_deg=148.0)
    _add_ground_plane()
    rdir = os.path.join(out_dir, "renders_exterior")
    os.makedirs(rdir, exist_ok=True)
    views = [
        ("ext_01_se_corner_hero.png",     to_world(31.0, -37.0, 6.0),   to_world(1.0, -4.0, 6.2),   30.0),
        ("ext_02_south_front.png",        to_world(-2.5, -42.0, 4.5),   to_world(-1.5, -15.0, 6.5), 32.0),
        ("ext_03_se_portico_closeup.png", to_world(21.5, -27.5, 2.4),   to_world(9.8, -15.6, 3.2),  28.0),
        ("ext_04_east_russell_mid.png",   to_world(39.0, 0.5, 5.2),     to_world(11.0, 0.5, 6.8),   30.0),
        ("ext_05_ne_russell_oblique.png", to_world(33.0, 32.0, 5.5),    to_world(6.0, 6.0, 6.8),    30.0),
        ("ext_06_north_rear_canopy.png",  to_world(12.0, 40.0, 4.2),    to_world(3.0, 14.0, 5.8),   30.0),
        ("ext_07_sw_state_oblique.png",   to_world(-34.0, -35.0, 5.5),  to_world(-6.0, -11.0, 6.5), 30.0),
        ("ext_08_west_gable_end.png",     to_world(-37.0, -10.0, 5.0),  to_world(-11.0, -8.0, 6.8), 30.0),
        ("ext_09_nw_courtyard_court.png", to_world(-14.5, 17.5, 3.6),   to_world(-2.0, -2.5, 5.2),  24.0),
        ("ext_10_aerial_roof_top.png",    to_world(1.0, -24.0, 56.0),   to_world(-1.0, -2.0, 6.0),  28.0),
    ]
    for fn, loc, tgt, lens in views:
        if only and fn not in only:
            continue
        _render_cam(loc, tgt, os.path.join(rdir, fn), lens=lens)


def render_int(out_dir: str, samples: int, only: set[str] | None):
    bpy.ops.wm.open_mainfile(filepath=os.path.abspath(ASSET_PATH))
    _setup_cycles(samples, 960, 640, bg_strength=0.14, sun_elev_deg=38.0, sun_rot_deg=148.0)
    rdir = os.path.join(out_dir, "renders_interior")
    os.makedirs(rdir, exist_ok=True)
    views = [
        ("int_01_f1_parlor_trophies.png",   to_world(8.2, -13.6, 1.75),  to_world(-2.2, -11.2, 1.55), 22.0),
        ("int_02_f1_dining_hall.png",       to_world(5.2, -2.5, 1.85),   to_world(5.2, 9.6, 1.65),    22.0),
        ("int_03_f1_commercial_kitchen.png",to_world(3.0, 10.6, 1.75),   to_world(9.2, 14.2, 1.45),   22.0),
        ("int_04_f1_study_library.png",     to_world(-4.3, -11.0, 1.75), to_world(-8.8, -15.8, 1.40), 22.0),
        ("int_05_b1_chapter_hall.png",      to_world(-1.2, -14.0, -1.30),to_world(-12.5, -14.0, -1.55),22.0),
        ("int_06_b1_billiards_laundry.png", to_world(8.8, -14.8, -1.30), to_world(2.6, -10.8, -1.65), 22.0),
        ("int_07_f2_brother_suite.png",     to_world(10.3, 4.1, 5.25),   to_world(6.0, 1.2, 4.85),    20.0),
        ("int_08_f2_se_study_room.png",     to_world(5.4, -8.5, 5.25),   to_world(8.5, -13.6, 4.90),  22.0),
        ("int_09_f2_community_bath.png",    to_world(-5.7, -8.3, 5.25),  to_world(-9.6, -8.6, 4.85),  20.0),
        ("int_10_f4_cold_dorm.png",         to_world(5.2, 0.5, 11.20),   to_world(5.2, 10.5, 10.95),  22.0),
        ("int_11_west_stairwell.png",       to_world(-11.8, -9.8, 1.50), to_world(-12.3, -6.4, 2.35), 20.0),
        ("int_12_north_stairwell_top.png",  to_world(0.7, 12.1, 11.18),  to_world(0.7, 15.0, 10.45),  20.0),
        ("int_13_b1_laundry_boiler.png",    to_world(2.4, -2.0, -1.35),  to_world(7.2, 4.6, -1.65),   22.0),
        ("int_14_f1_house_director.png",    to_world(-10.1, -11.0, 1.65),to_world(-12.8, -15.4, 1.25), 22.0),
        ("int_15_f2_elevator_lounge.png",   to_world(3.0, -7.8, 5.25),   to_world(-4.8, -8.0, 4.95),  22.0),
        ("int_16_f4_elevator_lobby.png",    to_world(4.8, -12.6, 11.18), to_world(5.1, -5.6, 10.95),  22.0),
    ]
    for fn, loc, tgt, lens in views:
        if only and fn not in only:
            continue
        _render_cam(loc, tgt, os.path.join(rdir, fn), lens=lens)


def render_cut(out_dir: str, samples: int, only: set[str] | None = None):
    rdir = os.path.join(out_dir, "renders_interior")
    os.makedirs(rdir, exist_ok=True)
    for fn, z_cut in (("cutaway_b1.png", -0.80), ("cutaway_f1.png", 2.85),
                      ("cutaway_f2.png", 6.10), ("cutaway_f4.png", 11.45)):
        if only and fn not in only:
            continue
        bpy.ops.wm.open_mainfile(filepath=os.path.abspath(ASSET_PATH))
        _setup_cycles(samples, 1050, 960, bg_strength=0.18, sun_elev_deg=55.0, sun_rot_deg=140.0)
        cap_mat = bpy.data.materials.new("CutCap")
        cap_mat.use_nodes = True
        cap_mat.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.04, 0.04, 0.05, 1.0)
        for obj in list(bpy.data.objects):
            if obj.type != "MESH":
                continue
            mw = obj.matrix_world
            bm = bmesh.new()
            bm.from_mesh(obj.data)
            bmesh.ops.transform(bm, matrix=mw, verts=bm.verts)
            ret = bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:],
                                         plane_co=(0, 0, z_cut), plane_no=(0, 0, 1), clear_outer=True)
            cut_edges = [g for g in ret["geom_cut"] if isinstance(g, bmesh.types.BMEdge)]
            if cut_edges and z_cut > 0.0:
                cap_idx = len(obj.data.materials)
                obj.data.materials.append(cap_mat)
                res_cap = bmesh.ops.edgenet_fill(bm, edges=cut_edges)
                for f in res_cap.get("faces", []):
                    f.material_index = cap_idx
            bmesh.ops.transform(bm, matrix=mw.inverted(), verts=bm.verts)
            bm.to_mesh(obj.data)
            bm.free()
            obj.data.update()
        _render_cam(to_world(0.0, -1.0, 52.0), to_world(0.0, -1.0, z_cut - 1.5),
                    os.path.join(rdir, fn), ortho_scale=44.0)


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("--rev", default="r01")
    ap.add_argument("--mode", choices=["audit", "ext", "int", "cut"], default="audit")
    ap.add_argument("--samples", type=int, default=20)
    ap.add_argument("--only", default="")
    args = ap.parse_args(argv)
    out_dir = f"audit/{BUILDING_ID}/second_pass/revision_{args.rev}"
    only = {s.strip() for s in args.only.split(",") if s.strip()} if args.only else None
    if args.mode == "audit":
        run_audit(out_dir)
    elif args.mode == "ext":
        render_ext(out_dir, args.samples, only)
    elif args.mode == "int":
        render_int(out_dir, args.samples, only)
    elif args.mode == "cut":
        render_cut(out_dir, args.samples, only)


if __name__ == "__main__":
    main()
