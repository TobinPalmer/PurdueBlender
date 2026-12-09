"""Independent second-pass geometry, hygiene, SAT coplanar, glazing & Cycles visual
verification for R109 FarmHouse Fraternity, Purdue Chapter
(massing_farmhouse_fraternity_purdue_chapter_0b8908b) revision_r01.
"""
import hashlib
import json
import math
import os
import bmesh
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

BUILDING_ID = "massing_farmhouse_fraternity_purdue_chapter_0b8908b"
ASSET_PATH = f"modular/buildings/{BUILDING_ID}.blend"
SCENE_NAME = f"Building_{BUILDING_ID}"
COLL_NAME = f"Asset_{BUILDING_ID}"
ROOT_NAME = f"AssetRoot_{BUILDING_ID}"
OUT_DIR = f"audit/{BUILDING_ID}/second_pass/review_r01"
RENDER_DIR = f"{OUT_DIR}/renders"

ORIG_X, ORIG_Y = -492.66, -319.39
THETA = math.radians(0.55)
COS_T, SIN_T = math.cos(THETA), math.sin(THETA)


def to_world(u: float, v: float, z: float) -> Vector:
    return Vector((ORIG_X + u * COS_T - v * SIN_T, ORIG_Y + u * SIN_T + v * COS_T, z))


def to_local(p: Vector) -> tuple[float, float, float]:
    dx = p.x - ORIG_X
    dy = p.y - ORIG_Y
    return (dx * COS_T + dy * SIN_T, -dx * SIN_T + dy * COS_T, p.z)


def _poly_area_2d(poly):
    if len(poly) < 3:
        return 0.0
    return 0.5 * abs(
        sum(
            poly[i][0] * poly[(i + 1) % len(poly)][1]
            - poly[(i + 1) % len(poly)][0] * poly[i][1]
            for i in range(len(poly))
        )
    )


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

    sa = sum(
        clip[i][0] * clip[(i + 1) % len(clip)][1] - clip[(i + 1) % len(clip)][0] * clip[i][1]
        for i in range(len(clip))
    )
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


def setup_cycles(samples: int, w: int = 840, h: int = 540, bg_strength: float = 0.16,
                 sun_elev_deg: float = 36.0, sun_rot_deg: float = 152.0):
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = samples
    scene.cycles.use_denoising = True
    scene.cycles.use_light_tree = False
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

    world = bpy.data.worlds.new("VerifierWorld")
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


def add_ground_plane():
    bpy.ops.mesh.primitive_plane_add(size=180.0, location=to_world(0.0, 0.0, -0.02))
    gp = bpy.context.active_object
    m = bpy.data.materials.new("VerifierGround")
    m.use_nodes = True
    bsdf = m.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (0.30, 0.31, 0.27, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.92
    gp.data.materials.append(m)
    return gp


def render_cam(loc: Vector, tgt: Vector, out_path: str, lens: float = 26.0):
    scene = bpy.context.scene
    cam_d = bpy.data.cameras.new("VerifierCam")
    cam_d.lens = lens
    cam_d.clip_start = 0.05
    cam_d.clip_end = 500.0
    cam_o = bpy.data.objects.new("VerifierCam", cam_d)
    scene.collection.objects.link(cam_o)
    cam_o.location = loc
    cam_o.rotation_euler = (tgt - loc).to_track_quat("-Z", "Y").to_euler()
    scene.camera = cam_o
    scene.render.filepath = os.path.abspath(out_path)
    bpy.ops.render.render(write_still=True)
    bpy.data.objects.remove(cam_o, do_unlink=True)
    bpy.data.cameras.remove(cam_d, do_unlink=True)


def main():
    os.makedirs(RENDER_DIR, exist_ok=True)
    abspath = os.path.abspath(ASSET_PATH)
    sha256 = hashlib.sha256(open(abspath, "rb").read()).hexdigest()
    bpy.ops.wm.open_mainfile(filepath=abspath)

    scene = bpy.context.scene
    coll = bpy.data.collections.get(COLL_NAME)
    coll_objs = list(coll.all_objects) if coll else []
    coll_set = set(coll_objs)
    leaked = [o.name for o in bpy.data.objects if o not in coll_set]
    cameras = [o.name for o in bpy.data.objects if o.type == "CAMERA"]
    root_obj = bpy.data.objects.get(ROOT_NAME)
    root_loc = [round(x, 6) for x in root_obj.location] if root_obj else None

    meshes = [o for o in coll_objs if o.type == "MESH"]
    lights = [o for o in coll_objs if o.type == "LIGHT"]
    bad_lights = [
        o.name for o in lights
        if o.visible_camera or o.visible_glossy or o.visible_transmission
    ]

    unpacked_images = []
    packed_images = []
    for img in bpy.data.images:
        if img.source == "GENERATED":
            continue
        if img.packed_file is not None:
            packed_images.append(img.name)
        else:
            unpacked_images.append({"name": img.name, "filepath": img.filepath})

    ext_libs = [lib.filepath for lib in bpy.data.libraries]
    unpacked_fonts = [
        f.name for f in bpy.data.fonts
        if f.filepath not in ("", "<builtin>") and f.packed_file is None
    ]

    # Collect world-space faces + local bounds
    faces = []
    glass_faces = []
    w_min = [1e9, 1e9, 1e9]
    w_max = [-1e9, -1e9, -1e9]
    l_min = [1e9, 1e9, 1e9]
    l_max = [-1e9, -1e9, -1e9]
    total_verts = 0

    for o in meshes:
        mw = o.matrix_world
        nm = mw.to_3x3().inverted_safe().transposed()
        me = o.data
        total_verts += len(me.vertices)
        wvs = [mw @ v.co for v in me.vertices]
        for p in wvs:
            lp = to_local(p)
            for k in range(3):
                w_min[k] = min(w_min[k], p[k])
                w_max[k] = max(w_max[k], p[k])
                l_min[k] = min(l_min[k], lp[k])
                l_max[k] = max(l_max[k], lp[k])
        for poly in me.polygons:
            if poly.area < 1e-6:
                continue
            mname = (
                me.materials[poly.material_index].name
                if poly.material_index < len(me.materials) and me.materials[poly.material_index]
                else "NONE"
            )
            ws = [wvs[vi] for vi in poly.vertices]
            n = (nm @ poly.normal).normalized()
            c = mw @ poly.center
            bb_min = [min(p[k] for p in ws) for k in range(3)]
            bb_max = [max(p[k] for p in ws) for k in range(3)]
            rec = (o.name, mname, n, c, ws, bb_min, bb_max)
            faces.append(rec)
            if "glass_ext" in mname.lower():
                glass_faces.append(rec)

    # Strict same-facing 2D-clipped polygon SAT at BOTH <= 5.0 mm AND <= 6.0 mm (including intra-object)
    buckets = {}
    for idx, (oname, mname, n, c, ws, bmin, bmax) in enumerate(faces):
        qn = (round(n.x, 2), round(n.y, 2), round(n.z, 2))
        d = n.dot(c)
        bd = int(math.floor(d / 0.010))
        for off in (-1, 0, 1):
            buckets.setdefault((qn, bd + off), []).append(idx)

    seen_pairs = set()
    diff_5mm, same_5mm = [], []
    diff_6mm, same_6mm = [], []

    for _, idxs in buckets.items():
        if len(idxs) < 2:
            continue
        idxs.sort(key=lambda i: faces[i][5][0])
        for a_pos in range(len(idxs)):
            ia = idxs[a_pos]
            oa, ma, na, ca, wsa, bmina, bmaxa = faces[ia]
            for b_pos in range(a_pos + 1, len(idxs)):
                ib = idxs[b_pos]
                ob, mb, nb, cb, wsb, bminb, bmaxb = faces[ib]
                if bminb[0] > bmaxa[0] + 0.007:
                    break
                if (
                    bminb[1] > bmaxa[1] + 0.007
                    or bmaxb[1] < bmina[1] - 0.007
                    or bminb[2] > bmaxa[2] + 0.007
                    or bmaxb[2] < bmina[2] - 0.007
                ):
                    continue
                pair = (ia, ib) if ia < ib else (ib, ia)
                if pair in seen_pairs:
                    continue
                seen_pairs.add(pair)
                if na.dot(nb) < 0.99:
                    continue
                pdist = abs((cb - ca).dot(na))
                if pdist > 0.006:
                    continue
                ref = Vector((0, 0, 1)) if abs(na.z) < 0.9 else Vector((1, 0, 0))
                t1 = na.cross(ref).normalized()
                t2 = na.cross(t1).normalized()
                p2a = [((p - ca).dot(t1), (p - ca).dot(t2)) for p in wsa]
                p2b = [((p - ca).dot(t1), (p - ca).dot(t2)) for p in wsb]
                clip = _clip_poly_2d(p2a, p2b)
                area = _poly_area_2d(clip)
                if ma != mb and area >= 0.0005:
                    rec = {
                        "obj_a": oa, "obj_b": ob, "mat_a": ma, "mat_b": mb,
                        "local_center": [round(x, 3) for x in to_local(ca)],
                        "plane_dist_mm": round(pdist * 1000.0, 3),
                        "area_m2": round(area, 5),
                    }
                    diff_6mm.append(rec)
                    if pdist <= 0.005:
                        diff_5mm.append(rec)
                elif ma == mb and area >= 0.004:
                    rec = {
                        "obj_a": oa, "obj_b": ob, "mat": ma,
                        "local_center": [round(x, 3) for x in to_local(ca)],
                        "plane_dist_mm": round(pdist * 1000.0, 3),
                        "area_m2": round(area, 5),
                    }
                    same_6mm.append(rec)
                    if pdist <= 0.005:
                        same_5mm.append(rec)

    # Strict 4-quadrant 0.45 m BVH blocked glazing raycast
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

    blocked_45 = []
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
                hp = bvh.ray_cast(sp + n * 0.03, n, 0.45)
                hm = bvh.ray_cast(sp - n * 0.03, -n, 0.45)
                if hp[0] is not None and hm[0] is not None:
                    blk += 1
        if blk >= 3:
            blocked_45.append({
                "local_center": [round(x, 3) for x in to_local(c)],
                "blocked_quads": blk,
            })

    report = {
        "building_id": BUILDING_ID,
        "asset_path": ASSET_PATH,
        "asset_sha256": sha256,
        "scene_name": scene.name,
        "scene_matches": scene.name == SCENE_NAME,
        "collection_name": COLL_NAME,
        "collection_exists": coll is not None,
        "root_name": ROOT_NAME,
        "root_exists": root_obj is not None,
        "root_location": root_loc,
        "objects_in_collection": len(coll_objs),
        "mesh_objects": [o.name for o in meshes],
        "total_verts": total_verts,
        "total_faces": len(faces),
        "light_count": len(lights),
        "bad_visible_lights": bad_lights,
        "leaked_objects": leaked,
        "cameras_in_asset": cameras,
        "packed_images": packed_images,
        "unpacked_images": unpacked_images,
        "external_libraries": ext_libs,
        "unpacked_fonts": unpacked_fonts,
        "bounds_world_min": [round(x, 4) for x in w_min],
        "bounds_world_max": [round(x, 4) for x in w_max],
        "bounds_local_min": [round(x, 4) for x in l_min],
        "bounds_local_max": [round(x, 4) for x in l_max],
        "size_local_m": [round(l_max[i] - l_min[i], 4) for i in range(3)],
        "sat_diff_5mm": len(diff_5mm),
        "sat_same_5mm": len(same_5mm),
        "sat_diff_6mm": len(diff_6mm),
        "sat_same_6mm": len(same_6mm),
        "sat_diff_6mm_samples": diff_6mm[:15],
        "sat_same_6mm_samples": same_6mm[:15],
        "glass_ext_faces": len(glass_faces),
        "blocked_glass_45cm": len(blocked_45),
        "blocked_glass_samples": blocked_45[:12],
    }
    with open(f"{OUT_DIR}/inspection_report.json", "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)
    print("VERIFY_SUMMARY:", json.dumps({
        k: v for k, v in report.items()
        if not k.endswith("_samples") and k != "mesh_objects" and k != "packed_images"
    }))

    # Render 3 independent neutral-daylight exterior closeups
    setup_cycles(samples=14, w=840, h=540, bg_strength=0.16, sun_elev_deg=36.0, sun_rot_deg=152.0)
    gp = add_ground_plane()
    ext_views = [
        ("ext_p01_se_crest_door_closeup.png", to_world(19.5, -26.5, 4.4), to_world(9.8, -14.8, 5.2), 26.0),
        ("ext_p02_south_swing_frieze.png",    to_world(1.0, -30.5, 3.8),  to_world(1.0, -15.5, 5.0), 26.0),
        ("ext_p03_ne_gable_bar_louver.png",   to_world(23.0, 26.5, 6.0),  to_world(8.0, 11.5, 8.2),  28.0),
    ]
    for fn, loc, tgt, lens in ext_views:
        render_cam(loc, tgt, f"{RENDER_DIR}/{fn}", lens=lens)

    bpy.data.objects.remove(gp, do_unlink=True)

    # Render 6 independent 100%-native-lit interior probes
    setup_cycles(samples=16, w=840, h=540, bg_strength=0.14, sun_elev_deg=36.0, sun_rot_deg=152.0)
    int_views = [
        ("int_p01_b1_laundry_north.png",          to_world(5.2, 1.5, -1.25),   to_world(6.0, 12.0, -1.45),  22.0),
        ("int_p02_f1_house_director_office.png",  to_world(-10.2, -11.5, 1.70),to_world(-12.8, -15.5, 1.35),22.0),
        ("int_p03_f1_ada_restroom.png",           to_world(-7.2, -7.5, 1.70),  to_world(-10.2, -9.2, 1.30), 20.0),
        ("int_p04_f2_elevator_lounge_hall.png",   to_world(4.8, -8.0, 5.25),   to_world(-3.5, -8.5, 4.95),  22.0),
        ("int_p05_f2_se_study_brick_closeup.png", to_world(6.8, -11.0, 5.25),  to_world(9.6, -14.8, 5.10),  26.0),
        ("int_p06_f4_south_hall_elevator.png",    to_world(6.2, -13.2, 11.15), to_world(2.8, -4.5, 10.90),  22.0),
    ]
    for fn, loc, tgt, lens in int_views:
        render_cam(loc, tgt, f"{RENDER_DIR}/{fn}", lens=lens)

    print("ALL_PROBES_DONE")


if __name__ == "__main__":
    main()
