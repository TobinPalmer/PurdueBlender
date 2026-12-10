"""Fresh-open verifier-parity technical audit + 26-view Cycles METAL GPU render suite for
R214 Alpha Omicron Pi (massing_house_970455277_a3fb72a, 242 S. Grant St / FID 929) revision_r01."""
import bpy
import bmesh
import hashlib
import json
import math
import os
import time
from collections import defaultdict
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ASSET_ID = "massing_house_970455277_a3fb72a"
ROOT_DIR = Path("/Users/tobin/Documents/Code/Blender/PurdueMap")
BLEND_PATH = ROOT_DIR / "modular/buildings" / f"{ASSET_ID}.blend"
REV_DIR = ROOT_DIR / "audit" / ASSET_ID / "second_pass/revision_r01"
EXT_DIR = REV_DIR / "renders_exterior"
INT_DIR = REV_DIR / "renders_interior"
EXT_DIR.mkdir(parents=True, exist_ok=True)
INT_DIR.mkdir(parents=True, exist_ok=True)


def sha256_file(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def clip_poly_2d(subject, clip):
    def inside(p, a, b):
        return (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0]) >= -1e-9

    def intersect(p1, p2, a, b):
        dx1, dy1 = p2[0] - p1[0], p2[1] - p1[1]
        dx2, dy2 = b[0] - a[0], b[1] - a[1]
        den = dx1 * dy2 - dy1 * dx2
        if abs(den) < 1e-12:
            return p1
        t = ((a[0] - p1[0]) * dy2 - (a[1] - p1[1]) * dx2) / den
        return (p1[0] + t * dx1, p1[1] + t * dy1)

    out = list(subject)
    for i in range(len(clip)):
        a, b = clip[i], clip[(i + 1) % len(clip)]
        inp, out = out, []
        if not inp:
            break
        s = inp[-1]
        for e in inp:
            if inside(e, a, b):
                if not inside(s, a, b):
                    out.append(intersect(s, e, a, b))
                out.append(e)
            elif inside(s, a, b):
                out.append(intersect(s, e, a, b))
            s = e
    return out


def poly_area_2d(pts):
    if len(pts) < 3:
        return 0.0
    return 0.5 * abs(sum(pts[i][0] * pts[(i + 1) % len(pts)][1] - pts[(i + 1) % len(pts)][0] * pts[i][1] for i in range(len(pts))))


def ensure_ccw_2d(pts):
    a = sum(pts[i][0] * pts[(i + 1) % len(pts)][1] - pts[(i + 1) % len(pts)][0] * pts[i][1] for i in range(len(pts)))
    return list(reversed(pts)) if a < 0 else list(pts)


def run_fresh_open_audit() -> dict:
    bpy.ops.wm.open_mainfile(filepath=str(BLEND_PATH))
    scene = bpy.context.scene
    colls = list(scene.collection.children)
    coll = colls[0] if colls else None
    mesh_objs = [o for o in coll.objects if o.type == "MESH"] if coll else []
    light_objs = [o for o in coll.objects if o.type == "LIGHT"] if coll else []
    root_objs = [o for o in coll.objects if o.type == "EMPTY" and o.name == f"AssetRoot_{ASSET_ID}"] if coll else []

    unparented = [o.name for o in coll.objects if o.parent is None and o.name != f"AssetRoot_{ASSET_ID}"]
    vis_lights = [o.name for o in light_objs if o.visible_camera]
    unpacked = [img.name for img in bpy.data.images if img.packed_file is None]
    flat_mats = [m.name for m in bpy.data.materials if (not m.node_tree) or len(m.node_tree.nodes) <= 2]

    xs, ys, zs = [], [], []
    all_faces, all_tv, all_ti, tri_c, comps = [], [], [], [], []
    inv_shells, mirrored_uvs = [], []
    tot_closed = 0
    shell_names = {
        "AOII_Podium_Parking", "AOII_Exterior_Shell", "AOII_Exterior_Trim", "AOII_Roof_And_Mech",
        "AOII_L0_Interior", "AOII_L1_Structure", "AOII_L2_Structure", "AOII_L3_Structure",
    }
    tot_v = sum(len(o.data.vertices) for o in mesh_objs)
    tot_f = sum(len(o.data.polygons) for o in mesh_objs)

    for o in mesh_objs:
        for corner in o.bound_box:
            w = o.matrix_world @ Vector(corner)
            xs.append(w.x); ys.append(w.y); zs.append(w.z)
        bm = bmesh.new(); bm.from_mesh(o.data); bm.transform(o.matrix_world)
        bm.faces.ensure_lookup_table(); bm.edges.ensure_lookup_table()
        uv_layer = bm.loops.layers.uv.active
        vis = set()
        for f in bm.faces:
            if f.index in vis:
                continue
            comp, st = [], [f]; vis.add(f.index)
            while st:
                cur = st.pop(); comp.append(cur)
                for e in cur.edges:
                    for nf in e.link_faces:
                        if nf.index not in vis:
                            vis.add(nf.index); st.append(nf)
            vcos = [v.co.copy() for v in {v for fc in comp for v in fc.verts}]
            if len(comp) >= 4 and all(len(e.link_faces) == 2 for fc in comp for e in fc.edges):
                tot_closed += 1
                ctr = sum(vcos, Vector()) / len(vcos)
                vol = sum((fc.verts[0].co - ctr).dot((fc.verts[k].co - ctr).cross(fc.verts[k + 1].co - ctr))
                          for fc in comp for k in range(1, len(fc.verts) - 1))
                if vol < -1e-9:
                    inv_shells.append(o.name)
            cid = len(comps)
            m0 = o.data.materials[comp[0].material_index].name if comp[0].material_index < len(o.data.materials) else "NONE"
            comps.append({
                "id": cid, "obj": o.name, "mat": m0, "verts": vcos, "zmin": min(v.z for v in vcos),
                "bmin": Vector((min(v.x for v in vcos), min(v.y for v in vcos), min(v.z for v in vcos))),
                "bmax": Vector((max(v.x for v in vcos), max(v.y for v in vcos), max(v.z for v in vcos))),
                "is_shell": o.name in shell_names,
            })
            for fc in comp:
                fvs = [v.co.copy() for v in fc.verts]
                mname = o.data.materials[fc.material_index].name if fc.material_index < len(o.data.materials) else "NONE"
                n = fc.normal.copy()
                if n.length > 1e-8:
                    n.normalize()
                    all_faces.append((o.name, mname, n, fvs,
                                      Vector((min(p.x for p in fvs), min(p.y for p in fvs), min(p.z for p in fvs))),
                                      Vector((max(p.x for p in fvs), max(p.y for p in fvs), max(p.z for p in fvs))),
                                      fc.calc_center_median()))
                if uv_layer and mname in ("mat_composite", "mat_rose_art", "mat_umbrella", "mat_bench_sign", "mat_persian", "mat_plaque_242"):
                    uvs = [l[uv_layer].uv.copy() for l in fc.loops]
                    u_area = sum((uvs[k] - uvs[0]).x * (uvs[k + 1] - uvs[0]).y - (uvs[k] - uvs[0]).y * (uvs[k + 1] - uvs[0]).x
                                 for k in range(1, len(uvs) - 1))
                    if u_area < -1e-6:
                        mirrored_uvs.append(mname)
                bi = len(all_tv); all_tv.extend(fvs)
                for k in range(1, len(fvs) - 1):
                    all_ti.append((bi, bi + k, bi + k + 1)); tri_c.append(cid)
        bm.free()

    # Strict 2D-clipped SAT (4mm & 6mm)
    sat = {"4mm": {"diff": 0, "cross": 0, "same": 0}, "6mm": {"diff": 0, "cross": 0, "same": 0}}
    buckets = defaultdict(list)
    for idx, f in enumerate(all_faces):
        n = f[2]; buckets[(round(n.x * 20), round(n.y * 20), round(n.z * 20))].append(idx)
    checked = set()
    for key, idxs in buckets.items():
        cand = []
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                for dz in (-1, 0, 1):
                    nk = (key[0] + dx, key[1] + dy, key[2] + dz)
                    if nk in buckets:
                        cand.extend(buckets[nk])
        n_rep = all_faces[idxs[0]][2]
        cs = sorted([(all_faces[j][2].dot(all_faces[j][3][0]) if all_faces[j][2].dot(n_rep) > 0 else -all_faces[j][2].dot(all_faces[j][3][0]), j) for j in set(cand)])
        for ai in range(len(cs)):
            da, i = cs[ai]; fi = all_faces[i]
            for bi in range(ai + 1, len(cs)):
                db, j = cs[bi]
                if db - da > 0.008:
                    break
                pair = (i, j) if i < j else (j, i)
                if pair in checked:
                    continue
                checked.add(pair)
                fj = all_faces[j]
                if fi[2].dot(fj[2]) < 0.96:
                    continue
                if (fi[4].x > fj[5].x + 0.0065 or fj[4].x > fi[5].x + 0.0065 or
                    fi[4].y > fj[5].y + 0.0065 or fj[4].y > fi[5].y + 0.0065 or
                    fi[4].z > fj[5].z + 0.0065 or fj[4].z > fi[5].z + 0.0065):
                    continue
                dist = abs((fj[6] - fi[6]).dot(fi[2]))
                if dist > 0.006:
                    continue
                n = fi[2]; ax = Vector((1, 0, 0)) if abs(n.x) < 0.85 else Vector((0, 1, 0))
                u = n.cross(ax).normalized(); v = n.cross(u).normalized(); p0 = fi[6]
                inter = clip_poly_2d(ensure_ccw_2d([((q - p0).dot(u), (q - p0).dot(v)) for q in fi[3]]),
                                     ensure_ccw_2d([((q - p0).dot(u), (q - p0).dot(v)) for q in fj[3]]))
                if poly_area_2d(inter) < 1e-4:
                    continue
                cat = "diff" if fi[1] != fj[1] else ("cross" if fi[0] != fj[0] else "same")
                if dist <= 0.004:
                    sat["4mm"][cat] += 1
                sat["6mm"][cat] += 1

    # Symmetric connected-component floating (>18mm)
    comp_tris = defaultdict(list)
    for ti, t in enumerate(all_ti):
        comp_tris[tri_c[ti]].append(t)
    sv, st = [], []
    for cid, c in enumerate(comps):
        if c["is_shell"]:
            for a, b, cc in comp_tris[cid]:
                bi = len(sv); sv.extend((all_tv[a], all_tv[b], all_tv[cc])); st.append((bi, bi + 1, bi + 2))
    sbvh = BVHTree.FromPolygons(sv, st)
    grounded = {c["id"] for c in comps if c["is_shell"] or c["zmin"] <= 0.025}
    for c in comps:
        if c["id"] in grounded:
            continue
        for v in c["verts"]:
            loc, _, _, d = sbvh.find_nearest(v, 0.020)
            if loc is not None and d <= 0.018:
                grounded.add(c["id"]); break
    cbvh_c = {}
    def get_cb(cid):
        if cid not in cbvh_c:
            cv, ct = [], []
            for a, b, cc in comp_tris[cid]:
                bi = len(cv); cv.extend((all_tv[a], all_tv[b], all_tv[cc])); ct.append((bi, bi + 1, bi + 2))
            cbvh_c[cid] = BVHTree.FromPolygons(cv, ct)
        return cbvh_c[cid]
    ungr = [c["id"] for c in comps if c["id"] not in grounded]
    changed = True
    while changed and ungr:
        changed = False; fv, ft = [], []
        for cid in grounded:
            if not comps[cid]["is_shell"]:
                for a, b, cc in comp_tris[cid]:
                    bi = len(fv); fv.extend((all_tv[a], all_tv[b], all_tv[cc])); ft.append((bi, bi + 1, bi + 2))
        fbvh = BVHTree.FromPolygons(fv, ft) if ft else None
        still = []
        for cid in ungr:
            c = comps[cid]; ok = False
            if fbvh:
                for v in c["verts"]:
                    loc, _, _, d = fbvh.find_nearest(v, 0.020)
                    if loc is not None and d <= 0.018:
                        ok = True; break
            if not ok:
                cb = get_cb(cid)
                for gcid in grounded:
                    gc = comps[gcid]
                    if (gc["bmin"].x > c["bmax"].x + 0.02 or c["bmin"].x > gc["bmax"].x + 0.02 or
                        gc["bmin"].y > c["bmax"].y + 0.02 or c["bmin"].y > gc["bmax"].y + 0.02 or
                        gc["bmin"].z > c["bmax"].z + 0.02 or c["bmin"].z > gc["bmax"].z + 0.02):
                        continue
                    for v in gc["verts"]:
                        loc, _, _, d = cb.find_nearest(v, 0.020)
                        if loc is not None and d <= 0.018:
                            ok = True; break
                    if ok:
                        break
            if ok:
                grounded.add(cid); changed = True
            else:
                still.append(cid)
        ungr = still

    # Exterior glazing blocked & sky-leaks
    solid_v, solid_t = [], []
    for ti, (a, b, cc) in enumerate(all_ti):
        if comps[tri_c[ti]]["obj"] != "AOII_Exterior_Glazing":
            bi = len(solid_v); solid_v.extend((all_tv[a], all_tv[b], all_tv[cc])); solid_t.append((bi, bi + 1, bi + 2))
    solid_bvh = BVHTree.FromPolygons(solid_v, solid_t)
    glaze_faces = [f for f in all_faces if f[0] == "AOII_Exterior_Glazing"]
    blocked = 0
    for gf in glaze_faces:
        vs, n = gf[3], gf[2]
        if len(vs) != 4:
            continue
        nb = 0
        for u in (0.25, 0.50, 0.75):
            for v in (0.25, 0.50, 0.75):
                p = vs[0].lerp(vs[1], u).lerp(vs[3].lerp(vs[2], u), v)
                if solid_bvh.ray_cast(p + n * 0.035, n, 0.35)[0] is not None or solid_bvh.ray_cast(p - n * 0.035, -n, 0.35)[0] is not None:
                    nb += 1
        if nb >= 4:
            blocked += 1

    probes = [
        (-6.5, 0.0, 4.5), (3.0, 7.0, 4.5), (3.0, -7.0, 4.5), (-5.0, -8.5, 4.5), (-5.0, 6.8, 4.5), (3.0, -15.4, 4.5),
        (-6.5, 0.0, 7.7), (-5.0, -6.5, 7.7), (3.5, 5.0, 7.7), (-6.5, 0.0, 10.9), (-4.5, -11.4, 10.9), (-5.0, -6.5, 10.9),
        (-5.0, 5.8, 10.9), (-5.0, 11.7, 10.9), (3.5, -11.2, 10.9), (3.5, -6.0, 10.9), (3.5, -0.7, 10.9), (3.5, 5.0, 10.9), (3.5, 11.0, 10.9),
    ]
    sky_leaks = sum(1 for pt in probes if solid_bvh.ray_cast(Vector(pt), Vector((0, 0, 1)), 25.0)[0] is None)

    report = {
        "asset_id": ASSET_ID,
        "true_address": "242 S. Grant Street, West Lafayette, IN 47906 (Purdue GIS FID 929 / OSM Way 970455222 / Krittenbrink Architecture)",
        "relocation_target_campus_xy": [307.5, -753.6],
        "blend_path": str(BLEND_PATH),
        "blend_bytes": BLEND_PATH.stat().st_size,
        "blend_sha256": sha256_file(BLEND_PATH),
        "blender_version": bpy.app.version_string,
        "contract": {
            "scene_name": scene.name,
            "scene_ok": scene.name == f"Building_{ASSET_ID}",
            "sole_collection_ok": len(colls) == 1 and coll.name == f"Asset_{ASSET_ID}",
            "root_ok": len(root_objs) == 1,
            "total_objects": len(coll.objects),
            "mesh_objects": len(mesh_objs),
            "total_verts": tot_v,
            "total_faces": tot_f,
            "lights": len(light_objs),
            "visible_lights": len(vis_lights),
            "images": len(bpy.data.images),
            "unpacked_images": len(unpacked),
            "materials": len(bpy.data.materials),
            "flat_2node_materials": len(flat_mats),
            "stray_cameras": len(bpy.data.cameras),
            "stray_fonts": len(bpy.data.fonts),
            "stray_curves": len(bpy.data.curves),
            "external_libraries": len(bpy.data.libraries),
            "unparented_objects": len(unparented),
        },
        "bounds_local": {
            "x": [round(min(xs), 4), round(max(xs), 4)],
            "y": [round(min(ys), 4), round(max(ys), 4)],
            "z": [round(min(zs), 4), round(max(zs), 4)],
        },
        "gates": {
            "sat_4mm": sat["4mm"],
            "sat_6mm": sat["6mm"],
            "closed_shells": tot_closed,
            "inverted_closed_shells": len(inv_shells),
            "components": len(comps),
            "floating_gt_18mm": len(ungr),
            "exterior_glazing_panes": len(glaze_faces),
            "blocked_exterior_glazing": blocked,
            "sky_leaks": sky_leaks,
            "mirrored_art_uvs": len(mirrored_uvs),
        },
    }
    return report


def setup_cycles(scene, samples=32, res=(1280, 800), sun_elev_deg=34.0, sun_rot_deg=-130.0, exposure=0.0):
    scene.render.engine = "CYCLES"
    prefs = bpy.context.preferences.addons["cycles"].preferences
    prefs.compute_device_type = "METAL"
    prefs.get_devices()
    for d in prefs.devices:
        d.use = (d.type == "METAL")
    scene.cycles.device = "GPU"
    scene.cycles.samples = samples
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = 0.02
    scene.cycles.use_denoising = True
    scene.cycles.denoiser = "OPENIMAGEDENOISE"
    scene.cycles.max_bounces = 8
    scene.cycles.diffuse_bounces = 4
    scene.cycles.glossy_bounces = 4
    scene.cycles.transmission_bounces = 6
    scene.cycles.transparent_max_bounces = 8
    scene.render.resolution_x, scene.render.resolution_y = res
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Medium High Contrast"
    scene.view_settings.exposure = exposure

    world = bpy.data.worlds.new("AOII_Render_World")
    scene.world = world
    nt = world.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    sky = nt.nodes.new("ShaderNodeTexSky")
    sky.sky_type = "MULTIPLE_SCATTERING"
    sky.sun_disc = True
    sky.sun_elevation = math.radians(sun_elev_deg)
    sky.sun_rotation = math.radians(sun_rot_deg)
    if hasattr(sky, "air_density"):
        sky.air_density = 1.15
    bg.inputs["Strength"].default_value = 0.085
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])


def add_ground_plane(scene):
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=90.0)
    me = bpy.data.meshes.new("_RenderGround")
    bm.to_mesh(me); bm.free()
    m = bpy.data.materials.new("_RenderGrass")
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (0.14, 0.24, 0.10, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.92
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    me.materials.append(m)
    o = bpy.data.objects.new("_RenderGround", me)
    o.location = (0, 0, -0.02)
    scene.collection.objects.link(o)
    return o


def render_cam(scene, cam_obj, loc, target, out_path: Path, lens=28.0, ortho_scale=None):
    cam_obj.location = Vector(loc)
    d = Vector(target) - Vector(loc)
    cam_obj.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    if ortho_scale is not None:
        cam_obj.data.type = "ORTHO"
        cam_obj.data.ortho_scale = ortho_scale
    else:
        cam_obj.data.type = "PERSP"
        cam_obj.data.lens = lens
    cam_obj.data.clip_start = 0.05
    cam_obj.data.clip_end = 500.0
    scene.render.filepath = str(out_path)
    bpy.ops.render.render(write_still=True)


def render_cutaway(z_cut: float, out_path: Path, loc, target, ortho_scale=38.0):
    bpy.ops.wm.open_mainfile(filepath=str(BLEND_PATH))
    scene = bpy.context.scene
    setup_cycles(scene, samples=28, res=(1280, 960), sun_elev_deg=52.0, sun_rot_deg=-125.0, exposure=-0.35)
    # Clean horizontal bisect_plane across ALL mesh objects (clear_outer=True above z_cut)
    coll = scene.collection.children[0]
    for o in list(coll.objects):
        if o.type != "MESH":
            continue
        bm = bmesh.new()
        bm.from_mesh(o.data)
        bm.transform(o.matrix_world)
        geom = list(bm.verts) + list(bm.edges) + list(bm.faces)
        bmesh.ops.bisect_plane(bm, geom=geom, plane_co=(0, 0, z_cut), plane_no=(0, 0, 1), clear_outer=True, clear_inner=False)
        bm.transform(o.matrix_world.inverted())
        bm.to_mesh(o.data)
        bm.free()
        o.data.update()
    cam_d = bpy.data.cameras.new("_CutCam")
    cam_o = bpy.data.objects.new("_CutCam", cam_d)
    scene.collection.objects.link(cam_o)
    scene.camera = cam_o
    render_cam(scene, cam_o, loc, target, out_path, ortho_scale=ortho_scale)


def main():
    t0 = time.time()
    report = run_fresh_open_audit()
    with open(REV_DIR / "fresh_open_check.json", "w") as f:
        json.dump(report, f, indent=2)
    print("AUDIT_COMPLETE:", json.dumps(report["gates"]))

    # 1. EXTERIOR SUITE (10 views, calibrated golden afternoon SW sun lighting West & South facades cleanly!)
    bpy.ops.wm.open_mainfile(filepath=str(BLEND_PATH))
    scene = bpy.context.scene
    setup_cycles(scene, samples=32, res=(1280, 800), sun_elev_deg=34.0, sun_rot_deg=-130.0, exposure=-0.25)
    add_ground_plane(scene)
    cam_d = bpy.data.cameras.new("_ExtCam")
    cam_o = bpy.data.objects.new("_ExtCam", cam_d)
    scene.collection.objects.link(cam_o)
    scene.camera = cam_o

    ext_views = [
        ("ext_01_west_front_hero.png",          (-36.0, -3.5, 6.2),   (-4.0, 0.0, 7.6),   34.0, None),
        ("ext_02_sw_oblique_hero.png",          (-30.0, -31.0, 7.2),  (-3.0, -2.0, 7.2),  32.0, None),
        ("ext_03_se_east_parking_deck.png",     (32.0, -28.0, 7.5),   (3.0, -1.0, 6.8),   30.0, None),
        ("ext_04_nw_oblique_wicker_terrace.png",(-27.0, 29.0, 8.2),   (-2.5, 1.5, 7.2),   32.0, None),
        ("ext_05_closeup_portico_aoii_arches.png", (-21.5, -4.5, 4.2),(-10.5, 0.0, 5.2),  36.0, None),
        ("ext_06_closeup_north_wicker_terrace.png",(-11.2, 21.5, 5.6),(-3.2, 15.2, 3.8),  32.0, None),
        ("ext_07_closeup_west_red_bench.png",   (-12.2, 5.45, 4.55),  (-9.6, 5.45, 3.85), 28.0, None),
        ("ext_08_aerial_sw.png",                (-34.0, -34.0, 28.0), (-1.0, -1.0, 5.5),  35.0, None),
        ("ext_09_aerial_ne.png",                (35.0, 32.0, 26.0),   (0.5, 0.0, 5.5),    35.0, None),
        ("ext_10_aerial_nadir_top.png",         (1.5, -0.5, 65.0),    (1.5, -0.49, 6.0),  35.0, 46.0),
    ]
    # Rotate sun to SE for East views so East facade is warmly sunlit too!
    for fname, loc, tgt, lens, ortho in ext_views:
        sky = next(n for n in scene.world.node_tree.nodes if n.type == "TEX_SKY")
        if fname in ("ext_03_se_east_parking_deck.png", "ext_09_aerial_ne.png"):
            sky.sun_rotation = math.radians(65.0)
        elif fname in ("ext_04_nw_oblique_wicker_terrace.png", "ext_06_closeup_north_wicker_terrace.png"):
            sky.sun_rotation = math.radians(-55.0)
        else:
            sky.sun_rotation = math.radians(-130.0)
        render_cam(scene, cam_o, loc, tgt, EXT_DIR / fname, lens=lens, ortho_scale=ortho)
        print(f"RENDERED {fname} ({time.time()-t0:.1f}s)")

    # 2. INTERIOR SUITE (12 furnished rooms @ 24 spp Cycles METAL GPU w/ OpenImageDenoise & active warm AREA lights!)
    bpy.ops.wm.open_mainfile(filepath=str(BLEND_PATH))
    scene = bpy.context.scene
    setup_cycles(scene, samples=24, res=(1280, 800), sun_elev_deg=34.0, sun_rot_deg=-125.0, exposure=0.25)
    cam_d = bpy.data.cameras.new("_IntCam")
    cam_o = bpy.data.objects.new("_IntCam", cam_d)
    scene.collection.objects.link(cam_o)
    scene.camera = cam_o

    int_views = [
        ("int_01_l0_grade_vestibule_garage.png", (-10.2, -1.6, 1.65), (-3.0, -1.2, 1.45), 22.0),
        ("int_02_l1_grand_marble_foyer.png",     (-8.1, -3.2, 4.75),  (-5.6, 2.2, 4.45),  22.0),
        ("int_03_l1_coffered_dining_hall.png",   (-0.2, 1.5, 4.85),   (4.5, 10.5, 4.45),  22.0),
        ("int_04_l1_pocket_doors_teal_room.png", (-3.5, -5.7, 4.65),  (4.5, -5.7, 4.35),  24.0),
        ("int_05_l1_deep_teal_chapter_lounge.png",(0.2, -12.6, 4.75), (4.8, -4.8, 4.35),  22.0),
        ("int_06_l1_residential_lounge_stair.png",(-7.9, -5.0, 4.75), (-2.2, -10.8, 4.35),22.0),
        ("int_07_l1_mailroom_mudroom.png",       (-7.8, 4.8, 4.70),   (-2.6, 7.2, 4.45),  22.0),
        ("int_08_l1_se_commercial_kitchen.png",  (6.2, -14.5, 4.75),  (1.2, -16.2, 4.20), 21.0),
        ("int_09_l2_builtin_bunk_suite.png",     (-2.2, -6.3, 7.90),  (-7.8, -6.5, 7.55), 21.0),
        ("int_10_l2_teal_hex_bathroom.png",      (5.6, 4.4, 7.85),    (1.2, 5.4, 7.40),   20.0),
        ("int_11_l2_study_lounge_stairwell.png", (-8.1, -3.2, 7.90),  (-3.2, 1.4, 7.55),  22.0),
        ("int_12_l3_laundry_room.png",           (-7.0, 9.6, 11.10),  (-3.1, 11.5, 10.65),21.0),
    ]
    for fname, loc, tgt, lens in int_views:
        render_cam(scene, cam_o, loc, tgt, INT_DIR / fname, lens=lens)
        print(f"RENDERED {fname} ({time.time()-t0:.1f}s)")

    # 3. 4 FULL-FLOOR BISECT_PLANE CUTAWAYS (L0, L1, L2, L3!)
    cutaways = [
        ("cutaway_l0.png", 2.35,  (-18.0, -20.0, 26.0), (0.0, -0.5, 0.5), 40.0),
        ("cutaway_l1.png", 5.45,  (-18.0, -20.0, 30.0), (-0.5, -1.0, 3.6), 38.0),
        ("cutaway_l2.png", 8.65,  (-18.0, -20.0, 34.0), (-0.5, 0.0, 6.8), 35.0),
        ("cutaway_l3.png", 11.85, (-18.0, -20.0, 38.0), (-0.5, 0.0, 10.0), 35.0),
    ]
    for fname, zc, loc, tgt, oscl in cutaways:
        render_cutaway(zc, INT_DIR / fname, loc, tgt, ortho_scale=oscl)
        print(f"RENDERED {fname} ({time.time()-t0:.1f}s)")

    # Verify zero stale renders!
    blend_mtime = BLEND_PATH.stat().st_mtime
    all_pngs = sorted(list(EXT_DIR.glob("*.png")) + list(INT_DIR.glob("*.png")))
    stale = [p.name for p in all_pngs if p.stat().st_mtime < blend_mtime]
    meta = {
        "asset_id": ASSET_ID,
        "revision": "revision_r01",
        "true_address": "242 S. Grant Street, West Lafayette, IN 47906 (Purdue GIS FID 929 / OSM Way 970455222)",
        "relocation_target_campus_xy": [307.5, -753.6],
        "blend_sha256": report["blend_sha256"],
        "blend_bytes": report["blend_bytes"],
        "total_renders": len(all_pngs),
        "exterior_renders": [p.name for p in sorted(EXT_DIR.glob("*.png"))],
        "interior_renders": [p.name for p in sorted(INT_DIR.glob("*.png"))],
        "stale_renders": len(stale),
        "gates": report["gates"],
        "elapsed_sec": round(time.time() - t0, 1),
    }
    with open(REV_DIR / "metadata.json", "w") as f:
        json.dump(meta, f, indent=2)
    print(f"ALL_DONE total={len(all_pngs)} stale={len(stale)} elapsed={meta['elapsed_sec']}s")


if __name__ == "__main__":
    main()
