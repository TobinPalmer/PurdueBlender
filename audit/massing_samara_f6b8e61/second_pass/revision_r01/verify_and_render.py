"""
Fresh-open technical audit (SAT 4mm/6mm, blocked glazing, packed RGBA images, clean collection)
and neutral-daylight Cycles exterior + interior render suite for R192 SAMARA (massing_samara_f6b8e61) revision_r01.
"""
import bpy
import bmesh
import hashlib
import json
import math
import os
import pathlib
from datetime import datetime, timezone
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT = pathlib.Path(__file__).resolve().parents[4]
ID = "massing_samara_f6b8e61"
ASSET_PATH = ROOT / "modular" / "buildings" / f"{ID}.blend"
REV_DIR = ROOT / "audit" / ID / "second_pass" / "revision_r01"
EXT_DIR = REV_DIR / "renders_exterior"
INT_DIR = REV_DIR / "renders_interior"
EXT_DIR.mkdir(parents=True, exist_ok=True)
INT_DIR.mkdir(parents=True, exist_ok=True)

ANG = math.radians(-63.5)
UX, UY = math.cos(ANG), math.sin(ANG)
VX, VY = -math.sin(ANG), math.cos(ANG)
ANCHOR_X = -246.49671936035156
ANCHOR_Y = 1241.1124267578125


def to_world(lx, ly, z):
    return Vector((ANCHOR_X + UX * lx + VX * ly, ANCHOR_Y + UY * lx + VY * ly, z))


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def poly_clip_2d(subject, clip_poly):
    def inside(p, a, b):
        return (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0]) >= -1e-9

    def intersect(p1, p2, a, b):
        dx1, dy1 = p2[0] - p1[0], p2[1] - p1[1]
        dx2, dy2 = b[0] - a[0], b[1] - a[1]
        denom = dx1 * dy2 - dy1 * dx2
        if abs(denom) < 1e-12:
            return p1
        t = ((a[0] - p1[0]) * dy2 - (a[1] - p1[1]) * dx2) / denom
        return (p1[0] + t * dx1, p1[1] + t * dy1)

    out = list(subject)
    for i in range(len(clip_poly)):
        a, b = clip_poly[i], clip_poly[(i + 1) % len(clip_poly)]
        inp = out
        out = []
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
    a = 0.0
    for i in range(len(pts)):
        x0, y0 = pts[i]
        x1, y1 = pts[(i + 1) % len(pts)]
        a += x0 * y1 - x1 * y0
    return abs(a) * 0.5


def run_audit():
    asset_sha = sha256_file(ASSET_PATH)
    bpy.ops.wm.open_mainfile(filepath=str(ASSET_PATH))
    sc = bpy.context.scene
    col_name = f"Asset_{ID}"
    col = bpy.data.collections.get(col_name)
    if col is None:
        raise RuntimeError(f"Missing collection {col_name}")

    col_objs = list(col.objects)
    col_names = {o.name for o in col_objs}
    stray = [o.name for o in sc.objects if o.name not in col_names]
    meshes = [o for o in col_objs if o.type == "MESH"]
    lights = [o for o in col_objs if o.type == "LIGHT"]
    cameras = [o.name for o in sc.objects if o.type == "CAMERA"]
    fonts_objs = [o.name for o in sc.objects if o.type == "FONT"]
    bad_lights = [o.name for o in lights if o.visible_camera or o.visible_glossy or o.visible_transmission]

    imgs = [i for i in bpy.data.images if i.name not in ("Render Result", "Viewer Node")]
    packed_imgs = [i.name for i in imgs if i.packed_file is not None]
    unpacked_imgs = [{"name": i.name, "filepath": i.filepath} for i in imgs if i.packed_file is None]
    ext_libs = [lb.filepath for lb in bpy.data.libraries]

    mn = Vector((1e9, 1e9, 1e9))
    mx = Vector((-1e9, -1e9, -1e9))
    total_verts = total_faces = 0
    tris_data = []
    opaque_verts, opaque_polys, opaque_meta = [], [], []
    glazing_polys = []

    for ob in meshes:
        me = ob.data
        mw = ob.matrix_world
        total_verts += len(me.vertices)
        total_faces += len(me.polygons)
        for v in me.vertices:
            wp = mw @ v.co
            mn.x, mn.y, mn.z = min(mn.x, wp.x), min(mn.y, wp.y), min(mn.z, wp.z)
            mx.x, mx.y, mx.z = max(mx.x, wp.x), max(mx.y, wp.y), max(mx.z, wp.z)
        mats = [m.name if m else "<None>" for m in me.materials]

        bm = bmesh.new()
        bm.from_mesh(me)
        bmesh.ops.transform(bm, matrix=mw, verts=bm.verts)
        bmesh.ops.triangulate(bm, faces=bm.faces[:])
        bm.faces.ensure_lookup_table()
        for f in bm.faces:
            area = f.calc_area()
            if area < 1e-4:
                continue
            mat_name = mats[f.material_index] if f.material_index < len(mats) else "<None>"
            n = f.normal
            if n.length < 1e-6:
                continue
            n = n.normalized()
            pts3 = [v.co.copy() for v in f.verts]
            c = (pts3[0] + pts3[1] + pts3[2]) / 3.0
            is_glass = ("glass" in mat_name.lower() or "glaz" in mat_name.lower())
            if is_glass:
                if abs(n.z) < 0.35 and area > 0.05 and ob.name == "Samara_Windows_Doors_Glazing":
                    glazing_polys.append((ob.name, mat_name, c, n, area))
            else:
                bi = len(opaque_verts)
                opaque_verts.extend(pts3)
                opaque_polys.append((bi, bi + 1, bi + 2))
                opaque_meta.append((ob.name, mat_name))
            nkey = (round(n.x * 20), round(n.y * 20), round(n.z * 20))
            d = n.dot(c)
            tris_data.append((nkey, d, n, mat_name, ob.name, pts3, c))
        bm.free()

    # Exact SAT 4mm & 6mm overlap check (diff-material, cross-object same-material, same-object same-material)
    buckets = {}
    for td in tris_data:
        buckets.setdefault(td[0], []).append(td)

    diff_4, diff_6, xobj_4, xobj_6, sobj_4, sobj_6 = [], [], [], [], [], []
    for nkey, items in buckets.items():
        if len(items) < 2:
            continue
        items.sort(key=lambda x: x[1])
        n_ref = items[0][2]
        ref = Vector((0, 0, 1)) if abs(n_ref.z) < 0.9 else Vector((1, 0, 0))
        t1 = n_ref.cross(ref).normalized()
        t2 = n_ref.cross(t1).normalized()
        proj = []
        for it in items:
            p2 = [(p.dot(t1), p.dot(t2)) for p in it[5]]
            if (p2[1][0] - p2[0][0]) * (p2[2][1] - p2[0][1]) - (p2[1][1] - p2[0][1]) * (p2[2][0] - p2[0][0]) < 0:
                p2 = [p2[0], p2[2], p2[1]]
            xs = [q[0] for q in p2]
            ys = [q[1] for q in p2]
            proj.append((p2, (min(xs), max(xs), min(ys), max(ys))))
        m = len(items)
        for i in range(m):
            _, di, ni, mi, obi, _, ci = items[i]
            p2i, bi = proj[i]
            for j in range(i + 1, m):
                _, dj, nj, mj, obj, _, cj = items[j]
                gap = abs(dj - di)
                if gap > 0.0065:
                    break
                p2j, bj = proj[j]
                if bi[1] < bj[0] + 1e-4 or bj[1] < bi[0] + 1e-4 or bi[3] < bj[2] + 1e-4 or bj[3] < bi[2] + 1e-4:
                    continue
                clipped = poly_clip_2d(p2i, p2j)
                oa = poly_area_2d(clipped)
                if oa > 2e-4:
                    rec = {"gap_mm": round(gap * 1000, 2), "area_m2": round(oa, 4), "obj_a": obi, "mat_a": mi, "obj_b": obj, "mat_b": mj}
                    if mi != mj:
                        if gap <= 0.0045:
                            diff_4.append(rec)
                        if gap <= 0.0065:
                            diff_6.append(rec)
                    elif obi != obj:
                        if gap <= 0.0045:
                            xobj_4.append(rec)
                        if gap <= 0.0065:
                            xobj_6.append(rec)
                    else:
                        if gap <= 0.0045:
                            sobj_4.append(rec)
                        if gap <= 0.0065:
                            sobj_6.append(rec)

    # Blocked exterior glazing check (raycast <= 0.25m on both sides of glass pane)
    bvh = BVHTree.FromPolygons(opaque_verts, opaque_polys)
    blocked_glazing = []
    for obn, mn_g, c, n, area in glazing_polys:
        hit_p = bvh.ray_cast(c + n * 0.025, n, 0.20)
        hit_n = bvh.ray_cast(c - n * 0.025, -n, 0.20)
        if hit_p[0] is not None and hit_n[0] is not None:
            blocked_glazing.append({"obj": obn, "pos": [round(v, 3) for v in c], "hit_p": opaque_meta[hit_p[2]], "hit_n": opaque_meta[hit_n[2]]})

    audit = {
        "building_id": ID,
        "revision": "revision_r01",
        "asset_path": f"modular/buildings/{ID}.blend",
        "asset_sha256": asset_sha,
        "verified_at": datetime.now(timezone.utc).isoformat(),
        "scene_name": sc.name,
        "collection_name": col_name,
        "collections": [c.name for c in bpy.data.collections],
        "total_objects": len(col_objs),
        "mesh_objects": len(meshes),
        "light_objects": len(lights),
        "total_verts": total_verts,
        "total_faces": total_faces,
        "materials_count": len(bpy.data.materials),
        "packed_images_count": len(packed_imgs),
        "unpacked_images": unpacked_imgs,
        "external_libs": ext_libs,
        "stray_objects": stray,
        "leaked_cameras": cameras,
        "font_objects": fonts_objs,
        "bad_visible_lights": bad_lights,
        "bounds_world_m": {
            "x": [round(mn.x, 4), round(mx.x, 4)],
            "y": [round(mn.y, 4), round(mx.y, 4)],
            "z": [round(mn.z, 4), round(mx.z, 4)],
        },
        "sat_overlaps": {
            "diff_4mm": len(diff_4), "diff_6mm": len(diff_6),
            "xobj_same_4mm": len(xobj_4), "xobj_same_6mm": len(xobj_6),
            "sobj_same_4mm": len(sobj_4), "sobj_same_6mm": len(sobj_6),
            "samples": (diff_6 + xobj_6 + sobj_6)[:12],
        },
        "glazing_panes_checked": len(glazing_polys),
        "blocked_glazing_count": len(blocked_glazing),
        "blocked_glazing_samples": blocked_glazing[:6],
    }
    print("AUDIT_SUMMARY:", json.dumps({k: v for k, v in audit.items() if k != "blocked_glazing_samples"}, indent=2))
    return audit


def setup_render_rig():
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.samples = 40
    sc.cycles.use_denoising = True
    sc.cycles.max_bounces = 8
    sc.cycles.diffuse_bounces = 4
    sc.cycles.glossy_bounces = 4
    sc.cycles.transmission_bounces = 8
    sc.cycles.transparent_max_bounces = 8
    sc.view_settings.view_transform = "AgX"
    sc.view_settings.look = "AgX - Medium High Contrast"
    sc.render.image_settings.file_format = "PNG"

    # Neutral daylight sky world (in-memory only — NEVER saved back to .blend!)
    world = bpy.data.worlds.new("AuditSky")
    sc.world = world
    world.use_nodes = True
    nt = world.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    sky = nt.nodes.new("ShaderNodeTexSky")
    sky.sky_type = "MULTIPLE_SCATTERING"
    sky.sun_elevation = math.radians(36.0)
    sky.sun_rotation = math.radians(145.0)
    sky.air_density = 1.0
    bg.inputs["Strength"].default_value = 0.55
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])

    # Clean neutral lawn/ground plane strictly at Z = -0.004 m (in-memory only!)
    me = bpy.data.meshes.new("TempGround")
    g_pts = [to_world(x, y, -0.004) for x, y in [(-24, -22), (24, -22), (24, 20), (-24, 20)]]
    me.from_pydata(g_pts, [], [(0, 1, 2, 3)])
    gm = bpy.data.materials.new("TempGroundMat")
    gm.use_nodes = True
    bsdf = gm.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (0.16, 0.24, 0.13, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.92
    me.materials.append(gm)
    gob = bpy.data.objects.new("TempGround", me)
    sc.collection.objects.link(gob)

    cd = bpy.data.cameras.new("AuditCam")
    cam = bpy.data.objects.new("AuditCam", cd)
    sc.collection.objects.link(cam)
    sc.camera = cam
    return sc, cam, world


def render_view(sc, cam, out_path, loc_local, tgt_local, lens=28.0, res=(1280, 820), ortho_scale=None, samples=40):
    sc.render.resolution_x = res[0]
    sc.render.resolution_y = res[1]
    sc.cycles.samples = samples
    w_loc = to_world(*loc_local)
    w_tgt = to_world(*tgt_local)
    cam.location = w_loc
    if ortho_scale is not None:
        cam.data.type = "ORTHO"
        cam.data.ortho_scale = ortho_scale
        if abs(loc_local[0] - tgt_local[0]) < 1e-3 and abs(loc_local[1] - tgt_local[1]) < 1e-3:
            cam.rotation_euler = (0.0, 0.0, ANG)
        else:
            cam.rotation_euler = (w_tgt - w_loc).to_track_quat("-Z", "Y").to_euler()
    else:
        cam.data.type = "PERSP"
        cam.data.lens = lens
        cam.rotation_euler = (w_tgt - w_loc).to_track_quat("-Z", "Y").to_euler()
    sc.render.filepath = str(out_path)
    bpy.ops.render.render(write_still=True)


def main():
    audit = run_audit()
    sc, cam, world = setup_render_rig()

    # 1. Exterior Render Suite (8 comprehensive matched viewpoints)
    ext_views = [
        ("ext_01_wsw_entry_carport_hero.png", (4.5, -18.5, 2.3), (-1.5, -2.5, 1.8), 26.0, (1280, 820), None, 32),
        ("ext_02_ene_garden_pergola_hero.png", (16.5, 16.0, 3.8), (4.5, 3.0, 1.8), 28.0, (1280, 820), None, 32),
        ("ext_03_sse_terrace_bench_oblique.png", (21.5, -10.5, 4.5), (5.5, 2.0, 1.8), 30.0, (1280, 820), None, 32),
        ("ext_04_nnw_driveway_bedrooms_oblique.png", (-21.0, 12.5, 3.6), (-4.0, -1.5, 1.8), 28.0, (1280, 820), None, 32),
        ("ext_05_elev_wsw_entry.png", (0.5, -28.0, 2.4), (0.5, -2.0, 2.1), 35.0, (1280, 720), 32.0, 24),
        ("ext_06_elev_ene_pergola.png", (0.5, 26.0, 2.4), (0.5, 3.0, 2.1), 35.0, (1280, 720), 32.0, 24),
        ("ext_07_top_roof_plan.png", (0.5, -1.5, 42.0), (0.5, -1.5, 0.0), 35.0, (1200, 1000), 32.0, 24),
        ("ext_08_closeup_entry_soleri_fascia.png", (5.0, -9.8, 1.9), (0.6, -3.5, 2.0), 32.0, (1280, 820), None, 32),
    ]
    ext_rendered = []
    for fn, loc, tgt, lens, res, osc, smp in ext_views:
        p = EXT_DIR / fn
        render_view(sc, cam, p, loc, tgt, lens=lens, res=res, ortho_scale=osc, samples=smp)
        ext_rendered.append(str(p.relative_to(ROOT)))

    # 2. Interior Render Suite (10 comprehensive room & cutaway views — slightly softer sky so warm Wright lights shine!)
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs["Strength"].default_value = 0.35

    int_views = [
        # Living room looking SW toward 22-ft green banquette, 4 bookshelves, 3 slot windows, Samara rug & hassocks (matches wp_05!)
        ("int_01_living_banquette_rug_hero.png", (2.6, 4.1, 1.75), (7.6, -1.6, 1.25), 21.0, (1280, 820), None, 36),
        # Living room looking NW toward brick fireplace, glowing hearth, 3 dining steps, 6-bay pierced clerestory & lounge chairs (matches Sharing-Your-Love!)
        ("int_02_living_fireplace_clerestory_dining.png", (7.8, 0.4, 1.68), (1.6, 3.8, 1.58), 20.0, (1280, 820), None, 36),
        # Dining Room looking NE toward slab table, 6 Samara high-back chairs, Japanese floral screen & mitered corner (matches Daguerre 10.24-65!)
        ("int_03_dining_table_chairs_screen.png", (2.2, 4.3, 1.85), (0.1, 7.6, 1.55), 22.0, (1280, 820), None, 36),
        # Foyer & Entry Glass Bays looking WSW/SE
        ("int_04_foyer_entry_view.png", (-1.8, -1.1, 1.75), (2.2, -3.4, 1.65), 22.0, (1280, 820), None, 32),
        # Private Wing Hallway looking west down mahogany board-and-batten corridor (matches wp_04!)
        ("int_05_hallway_board_batten.png", (-2.6, 0.34, 1.65), (-8.5, 0.34, 1.55), 24.0, (1080, 1280), None, 32),
        # Usonian Kitchen "Workspace" behind fireplace (unobstructed inside view!)
        ("int_06_kitchen_workspace.png", (-1.35, 4.15, 1.85), (-1.35, 1.60, 1.22), 20.0, (1280, 820), None, 32),
        # Master Bedroom platform bed & iconic built-in dressing table/vanity
        ("int_07_master_bedroom_vanity.png", (-6.6, 1.7, 1.75), (-3.4, 3.8, 1.45), 20.0, (1280, 820), None, 32),
        # Dr. Christian's Study w/ professor's desk, bookshelves & sunlit garden doors
        ("int_08_study_professor_desk.png", (-9.4, -2.9, 1.75), (-5.5, -1.5, 1.50), 20.0, (1280, 820), None, 32),
        # Guest Bedroom (unobstructed from doorway looking across bed, desk, brick wall & ribbon windows!)
        ("int_09_guest_bedroom.png", (-9.35, 0.25, 1.75), (-11.9, 2.25, 1.25), 20.0, (1280, 820), None, 32),
    ]
    int_rendered = []
    for fn, loc, tgt, lens, res, osc, smp in int_views:
        p = INT_DIR / fn
        render_view(sc, cam, p, loc, tgt, lens=lens, res=res, ortho_scale=osc, samples=smp)
        int_rendered.append(str(p.relative_to(ROOT)))

    # 3. Full Architectural Cutaway Plan View (hide roofs/fascia/clerestory in-memory only to showcase ALL 11 furnished rooms!)
    for hide_name in ["Samara_Roofs_Soffits_Pergola", "Samara_Copper_Fascia_And_Chimney", "Samara_Clerestory_Samara_Motif"]:
        ob = bpy.data.objects.get(hide_name)
        if ob:
            ob.hide_render = True
    if bg:
        bg.inputs["Strength"].default_value = 0.60
    p_cut = INT_DIR / "int_10_plan_cutaway_all_rooms.png"
    render_view(sc, cam, p_cut, (0.0, 1.2, 22.0), (0.0, 1.2, 0.6), ortho_scale=28.0, res=(1400, 1080), samples=40)
    int_rendered.append(str(p_cut.relative_to(ROOT)))
    p_iso = INT_DIR / "int_11_iso_cutaway_interior.png"
    render_view(sc, cam, p_iso, (12.0, -14.0, 13.5), (0.0, 1.2, 0.8), lens=32.0, res=(1400, 960), samples=40)
    int_rendered.append(str(p_iso.relative_to(ROOT)))

    audit["renders_exterior"] = ext_rendered
    audit["renders_interior"] = int_rendered
    (REV_DIR / "metadata.json").write_text(json.dumps(audit, indent=2))
    print("VERIFY_AND_RENDER_COMPLETE | sha256=", audit["asset_sha256"])


if __name__ == "__main__":
    main()
