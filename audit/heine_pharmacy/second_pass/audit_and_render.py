"""Self-audit and interior/matched-angle renderer for Heine Pharmacy (RHPH).

Usage:
  # Audit only:
  blender --background --threads 2 modular/buildings/heine_pharmacy.blend \
      --python audit/heine_pharmacy/second_pass/audit_and_render.py < /dev/null -- --audit-only

  # Full matched-angle exterior + interior + cutaway renders:
  blender --background --threads 2 modular/buildings/heine_pharmacy.blend \
      --python audit/heine_pharmacy/second_pass/audit_and_render.py < /dev/null -- --out-ext <dir> --out-int <dir> --res 1000 --samples 24
"""
import bpy
import bmesh
import math
import os
import sys
import json
from mathutils import Vector

ASSET_COL = "Asset_heine_pharmacy"

# Main diagonal wing frame matching builder
V4 = (15.511, 33.991)
V5 = (36.169, 8.369)
V6 = (6.529, -15.552)
U_SW = Vector((V6[0] - V5[0], V6[1] - V5[1])).normalized()
U_NE = -U_SW
U_NW = Vector((V4[0] - V5[0], V4[1] - V5[1])).normalized()
U_SE = -U_NW

def diag_pt(s_sw, s_nw, z=0.0):
    return Vector((V5[0] + U_SW.x * s_sw + U_NW.x * s_nw,
                   V5[1] + U_SW.y * s_sw + U_NW.y * s_nw, z))


def _poly_area_2d(poly):
    a = 0.0
    for i in range(len(poly)):
        x1, y1 = poly[i]; x2, y2 = poly[(i + 1) % len(poly)]
        a += x1 * y2 - x2 * y1
    return 0.5 * a

def _clip_poly_2d(subject, clip):
    if _poly_area_2d(clip) < 0:
        clip = list(reversed(clip))
    out = list(subject)
    for i in range(len(clip)):
        if not out: return []
        x1, y1 = clip[i]; x2, y2 = clip[(i + 1) % len(clip)]
        ex, ey = x2 - x1, y2 - y1
        inp = out; out = []
        s = inp[-1]
        for e in inp:
            de = ex * (e[1] - y1) - ey * (e[0] - x1)
            ds = ex * (s[1] - y1) - ey * (s[0] - x1)
            if de >= -1e-7:
                if ds < -1e-7:
                    t = ds / (ds - de)
                    out.append((s[0] + t * (e[0] - s[0]), s[1] + t * (e[1] - s[1])))
                out.append(e)
            elif ds >= -1e-7:
                t = ds / (ds - de)
                out.append((s[0] + t * (e[0] - s[0]), s[1] + t * (e[1] - s[1])))
            s = e
    return out


def run_self_audit():
    col = bpy.data.collections.get(ASSET_COL)
    assert col is not None, f"Missing collection {ASSET_COL}"
    scene_objs = list(bpy.context.scene.objects)
    col_objs = list(col.objects)
    ext_imgs = [im.filepath for im in bpy.data.images if not im.packed_file and im.source == 'FILE']
    libs = [l.filepath for l in bpy.data.libraries]

    mesh_objs = [o for o in col_objs if o.type == 'MESH']
    glass_faces = []
    planes = {}
    for o in mesh_objs:
        mw = o.matrix_world
        me = o.data
        mats = [m.name if m else "NONE" for m in me.materials]
        for poly in me.polygons:
            if poly.area < 0.02:
                continue
            mat_name = mats[poly.material_index] if poly.material_index < len(mats) else "NONE"
            c = mw @ poly.center
            n = (mw.to_3x3() @ poly.normal).normalized()
            if "Exterior_Glazing" in mat_name:
                glass_faces.append((c, n, poly.area, o.name))
            sn = n
            if sn.x < -1e-4 or (abs(sn.x) <= 1e-4 and (sn.y < -1e-4 or (abs(sn.y) <= 1e-4 and sn.z < 0))):
                sn = -n
            d = n.dot(c)
            key = (round(n.x, 2), round(n.y, 2), round(n.z, 2), round(d * 500))
            ax = Vector((1, 0, 0)) if abs(n.x) < 0.8 else Vector((0, 1, 0))
            u = n.cross(ax).normalized()
            v = n.cross(u).normalized()
            vs = [mw @ me.vertices[vi].co for vi in poly.vertices]
            p2 = [(p.dot(u), p.dot(v)) for p in vs]
            us = [q[0] for q in p2]; vv = [q[1] for q in p2]
            planes.setdefault(key, []).append((min(us), max(us), min(vv), max(vv), p2, mat_name, o.name, c, n))

    diff_mat_overlaps = 0
    above_ground_overlaps = 0
    z0_overlaps = 0
    int_overlaps = 0
    samples = []
    for key, items in planes.items():
        if len(items) < 2:
            continue
        for i in range(len(items)):
            u0a, u1a, v0a, v1a, p2a, ma, oa, ca, na = items[i]
            for j in range(i + 1, len(items)):
                u0b, u1b, v0b, v1b, p2b, mb, ob, cb, nb = items[j]
                if ma == mb or na.dot(nb) < 0.9:
                    continue
                if min(u1a, u1b) - max(u0a, u0b) < 0.03 or min(v1a, v1b) - max(v0a, v0b) < 0.03:
                    continue
                inter = _clip_poly_2d(p2a, p2b)
                area = abs(_poly_area_2d(inter)) if len(inter) >= 3 else 0.0
                if area > 0.02:
                    diff_mat_overlaps += 1
                    if abs(ca.z) < 0.015 and abs(na.z) > 0.9:
                        z0_overlaps += 1
                    else:
                        above_ground_overlaps += 1
                    if "Interior" in oa or "Floor" in oa or "Interior" in ob or "Floor" in ob:
                        int_overlaps += 1
                    if len(samples) < 25:
                        samples.append(f"{oa}[{ma}] vs {ob}[{mb}] at ({ca.x:.2f},{ca.y:.2f},{ca.z:.2f}) n=({na.x:.2f},{na.y:.2f},{na.z:.2f}) dot={na.dot(nb):.2f} area={area:.3f}m2")

    # Check if any opaque interior wall/slab sits within 0.08m behind exterior glass blocking it!
    deps = bpy.context.evaluated_depsgraph_get()
    blocked_glass = 0
    blocked_samples = []
    for c, n, area, oname in glass_faces:
        # Raycast inward along -n from 3cm inside glass to 12cm inside glass
        hit, loc, _, _, hit_obj, _ = bpy.context.scene.ray_cast(deps, c - n * 0.03, -n, distance=0.14)
        if hit and hit_obj and hit_obj.name != oname:
            # Ignore window frames/sills/interior glass; flag solid plaster/slab/brick blocking center of glass
            blocked_glass += 1
            if len(blocked_samples) < 8:
                blocked_samples.append(f"glass at ({c.x:.2f},{c.y:.2f},{c.z:.2f}) hit {hit_obj.name} at d={(loc-c).length:.3f}")

    report = {
        "collection": ASSET_COL,
        "col_objects": len(col_objs),
        "scene_objects": len(scene_objs),
        "stray_objects": len(scene_objs) - len(col_objs),
        "external_images": len(ext_imgs),
        "external_libraries": len(libs),
        "exterior_glass_faces": len(glass_faces),
        "diff_mat_coplanar_overlaps": diff_mat_overlaps,
        "above_ground_overlaps": above_ground_overlaps,
        "z0_overlaps": z0_overlaps,
        "interior_coplanar_overlaps": int_overlaps,
        "blocked_glass_hits": blocked_glass,
        "overlap_samples": samples,
        "blocked_samples": blocked_samples,
    }
    print("SELF_AUDIT_JSON:", json.dumps(report, indent=2))
    return report


def setup_render(res=1000, samples=24):
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'
    sc.cycles.device = 'CPU'
    sc.cycles.samples = samples
    sc.cycles.use_denoising = True
    sc.cycles.max_bounces = 6
    sc.cycles.diffuse_bounces = 3
    sc.cycles.glossy_bounces = 3
    sc.cycles.transparent_max_bounces = 6
    sc.render.resolution_x = res
    sc.render.resolution_y = int(res * 0.72)
    sc.render.resolution_percentage = 100
    sc.render.image_settings.file_format = 'PNG'
    sc.view_settings.view_transform = 'AgX'
    sc.view_settings.look = 'AgX - Base Contrast'
    sc.view_settings.exposure = 0.0

    # Neutral daylight sky calibrated cleanly (no overexposure washout!)
    w = bpy.data.worlds.new("AuditSky")
    sc.world = w
    w.use_nodes = True
    nt = w.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Strength"].default_value = 0.16
    sky = nt.nodes.new("ShaderNodeTexSky")
    sky.sky_type = 'MULTIPLE_SCATTERING'
    sky.sun_elevation = math.radians(36.0)
    sky.sun_rotation = math.radians(135.0)
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])

    # Temporary ground plane for exterior views
    bpy.ops.mesh.primitive_plane_add(size=240.0, location=(0, 0, -0.02))
    gp = bpy.context.active_object
    gp.name = "_TMP_GROUND"
    gm = bpy.data.materials.new("_TMP_GroundMat")
    gm.use_nodes = True
    gm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.32, 0.33, 0.30, 1.0)
    gm.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.92
    gp.data.materials.append(gm)

    cam_d = bpy.data.cameras.new("_TMP_CAM")
    cam = bpy.data.objects.new("_TMP_CAM", cam_d)
    sc.collection.objects.link(cam)
    sc.camera = cam
    return sc, cam, gp, bg


def point_cam(cam, loc, target, lens=28.0, clip_start=0.1):
    cam.location = Vector(loc)
    direction = Vector(target) - Vector(loc)
    cam.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()
    cam.data.lens = lens
    cam.data.clip_start = clip_start
    cam.data.clip_end = 500.0


def render_matched_exterior(sc, cam, out_dir):
    os.makedirs(out_dir, exist_ok=True)
    # 1. H1 Matched NE Stadium Mall Drive eye-level view (looking straight at NE 6-stack / 5-arch facade!)
    ne_mid = diag_pt(0.0, 16.45, 9.2)
    h1_loc = diag_pt(-31.0, 14.5, 2.2)  # standing across Stadium Mall Drive looking SW at NE facade
    point_cam(cam, h1_loc, ne_mid, lens=26.0)
    sc.render.filepath = os.path.join(out_dir, "match_H1_ne_facade.png")
    bpy.ops.render.render(write_still=True)

    # 2. H2 Oblique NE/NW view (from north-northeast showing NE arcade + NW wing + lower West wing!)
    point_cam(cam, diag_pt(-26.0, 42.0, 7.5), diag_pt(10.0, 18.0, 8.5), lens=28.0)
    sc.render.filepath = os.path.join(out_dir, "match_H2_ne_nw_oblique.png")
    bpy.ops.render.render(write_still=True)

    # 3. SE Pharmacy Mall + SE 5-Bay Arcade + Curved Auditorium Junction
    point_cam(cam, (36.0, -44.0, 14.0), (10.0, -8.0, 8.5), lens=28.0)
    sc.render.filepath = os.path.join(out_dir, "match_SE_pharmacy_mall.png")
    bpy.ops.render.render(write_still=True)

    # 4. SW Curved Auditorium Wing + 5-Story Curved Collaboration Commons Wall + West Wing
    point_cam(cam, (-42.0, -56.0, 18.0), (-12.0, -14.0, 7.5), lens=28.0)
    sc.render.filepath = os.path.join(out_dir, "match_SW_auditorium_commons.png")
    bpy.ops.render.render(write_still=True)

    # 5. West University Street Elevation (3-story white TPO wing + projecting 1H06 vestibule!)
    point_cam(cam, (-68.0, -14.0, 14.0), (-26.0, -4.0, 7.5), lens=30.0)
    sc.render.filepath = os.path.join(out_dir, "match_West_university_st.png")
    bpy.ops.render.render(write_still=True)

    # 6. High Aerial Roof Match (exact north-up matching Esri z19 aerial!)
    point_cam(cam, (0.0, -24.0, 108.0), (0.0, 0.0, 10.0), lens=42.0)
    sc.render.filepath = os.path.join(out_dir, "match_aerial_roof.png")
    bpy.ops.render.render(write_still=True)


def render_interior_suite(sc, cam, gp, bg, out_dir, do_eye=True, do_cut=True, eye_range=None):
    os.makedirs(out_dir, exist_ok=True)
    # Slightly raise exposure for interior cameras so recessed architectural spaces read crisp & inviting
    sc.view_settings.exposure = 0.85

    # Eye-level interior shots (ALL inside real rooms, ZERO walls blocking camera!)
    int_views = [
        # 1. SHOWSTOPPER Collaboration Commons 2-Story Curved Atrium (matching dc_interior_01/04!)
        ("int_01_commons_atrium_curve.png", (-20.4, -7.8, 5.45), (-3.5, -10.5, 6.4), 20.0),
        # 2. Collaboration Commons Mezzanine + Floating Stair + Blue Accent Wall (matching dc_interior_02/03!)
        ("int_02_commons_mezzanine_stair.png", (-3.8, -11.4, 5.40), (-14.5, -3.2, 6.8), 20.0),
        # 3. Feature Branding Lounge ("PURDUE UNIVERSITY / College of Pharmacy", "WELCOME", Yellow Alcove! dc_interior_05/06/07!)
        ("int_03_commons_branding_welcome.png", (-5.4, -2.6, 5.35), (-4.2, 1.4, 5.25), 20.0),
        # 4. Renovated Active-Learning Classroom on F2 SE Wing (matching dc_interior_00!)
        ("int_04_f2_renovated_classroom.png", diag_pt(22.2, 4.8, 5.35), diag_pt(10.0, 2.8, 5.05), 22.0),
        # 5. Floor 1 Main NE Entrance Lobby (1H05 -> 1H09 + AED!)
        ("int_05_f1_main_lobby.png", diag_pt(1.6, 16.4, 1.65), diag_pt(11.0, 16.4, 1.55), 22.0),
        # 6. Floor 1 Purdue University Pharmacy (RHPH 118 — curved counter, OTC shelves, signage!)
        ("int_06_f1_purdue_pharmacy_118.png", diag_pt(6.6, 23.6, 1.65), diag_pt(1.6, 28.5, 1.55), 22.0),
        # 7. Floor 1 RHPH 172 Curved Fan 193-Seat Auditorium (dual screens, oak tiers, upholstered chairs!)
        ("int_07_f1_auditorium_172.png", (-3.5, -20.0, 2.65), (-10.2, -29.5, 1.55), 20.0),
        # 8. Floor 1 RHPH 164 70-Seat Tiered Lecture Hall
        ("int_08_f1_lecture_hall_164.png", (-22.8, -23.1, 2.45), (-22.8, -31.8, 1.55), 22.0),
        # 9. Floor 1 Central Dispensing & Compounding Lab (123)
        ("int_09_f1_dispensing_lab_123.png", diag_pt(16.6, 19.6, 1.65), diag_pt(30.0, 19.6, 1.35), 22.0),
        # 10. Floor 4 MCMP/IPPH Wet Chemistry Research Lab (open reagent rack, glassware, fume hood, safety cabinets!)
        ("int_10_f4_chemistry_research_lab.png", diag_pt(10.0, 1.7, 12.85), diag_pt(18.5, 4.4, 12.35), 21.0),
        # 11. Enclosed Illuminated Stairwell 1S03 (F1->F2 flights & handrails!)
        ("int_11_stairwell_1s03.png", diag_pt(12.2, 22.8, 1.65), diag_pt(14.8, 20.5, 2.45), 20.0),
        # 12. Floor 2 Core Pharmacy Practice Computer Simulation Lab (INT-5!)
        ("int_12_f2_core_computer_lab.png", diag_pt(32.5, 19.5, 5.40), diag_pt(17.0, 19.5, 4.95), 21.0),
        # 13. Floor 1 SE Executive Office Suite + Bookcase + Guest Chairs (INT-5!)
        ("int_13_f1_se_office_suite.png", diag_pt(10.0, 4.8, 1.60), diag_pt(13.5, 2.2, 1.20), 22.0),
        # 14. Floor 2 Core ADA Restroom Suite (stalls, toilets, vanity, mirror! INT-5!)
        ("int_14_f2_restroom.png", diag_pt(16.4, 12.0, 5.35), diag_pt(21.0, 11.8, 4.95), 20.0),
    ]
    if do_eye:
        sub = int_views[eye_range[0]:eye_range[1]] if eye_range else int_views
        for fname, loc, tgt, lens in sub:
            point_cam(cam, loc, tgt, lens=lens)
            sc.render.filepath = os.path.join(out_dir, fname)
            bpy.ops.render.render(write_still=True)

    if not do_cut:
        return

    # Cutaway Architectural Floor Plans (F1, F2, F3, F4) with balanced blueprint contrast!
    gp.hide_render = True
    sc.view_settings.exposure = -0.15
    bg.inputs["Strength"].default_value = 0.16
    cut_levels = [
        ("cutaway_floor1_plan.png", 3.10, (0.0, -5.0, 82.0), (0.0, -5.0, 0.0)),
        ("cutaway_floor2_commons_plan.png", 6.80, (0.0, -2.0, 80.0), (0.0, -2.0, 3.72)),
        ("cutaway_floor3_mezzanine_plan.png", 10.50, (0.0, -2.0, 80.0), (0.0, -2.0, 7.44)),
        ("cutaway_floor4_labs_plan.png", 14.20, (5.0, 5.0, 74.0), (5.0, 5.0, 11.16)),
    ]
    col = bpy.data.collections[ASSET_COL]
    mesh_objs = [o for o in col.objects if o.type == 'MESH']
    # Build a single reusable slicing box above z_cut using temporary boolean modifier? Even faster & cleaner:
    # Delete/restore copies OR use Blender's camera clipping / bmesh bisect on duplicate cutaway copies!
    for fname, z_cut, cam_loc, cam_tgt in cut_levels:
        tmp_objs = []
        for o in mesh_objs:
            o.hide_render = True
            me_copy = o.data.copy()
            bm = bmesh.new()
            bm.from_mesh(me_copy)
            # Transform to world, bisect at z_cut clearing everything above z_cut!
            bmesh.ops.transform(bm, matrix=o.matrix_world, verts=bm.verts)
            geom = list(bm.verts) + list(bm.edges) + list(bm.faces)
            bmesh.ops.bisect_plane(bm, geom=geom, plane_co=(0, 0, z_cut), plane_no=(0, 0, 1), clear_outer=True)
            bm.to_mesh(me_copy)
            bm.free()
            co = bpy.data.objects.new(f"_CUT_{o.name}", me_copy)
            sc.collection.objects.link(co)
            tmp_objs.append(co)
        point_cam(cam, cam_loc, cam_tgt, lens=36.0)
        sc.render.filepath = os.path.join(out_dir, fname)
        bpy.ops.render.render(write_still=True)
        for co in tmp_objs:
            me = co.data
            bpy.data.objects.remove(co, do_unlink=True)
            bpy.data.meshes.remove(me)
        for o in mesh_objs:
            o.hide_render = False


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    audit_only = "--audit-only" in argv
    res = 1000
    samples = 24
    out_ext = ""
    out_int = ""
    for i, a in enumerate(argv):
        if a == "--res" and i + 1 < len(argv): res = int(argv[i + 1])
        if a == "--samples" and i + 1 < len(argv): samples = int(argv[i + 1])
        if a == "--out-ext" and i + 1 < len(argv): out_ext = os.path.abspath(argv[i + 1])
        if a == "--out-int" and i + 1 < len(argv): out_int = os.path.abspath(argv[i + 1])

    run_self_audit()
    if audit_only:
        return
    only_eye = "--only-eye" in argv
    only_cut = "--only-cut" in argv
    eye_range = None
    for i, a in enumerate(argv):
        if a == "--eye-range" and i + 2 < len(argv):
            eye_range = (int(argv[i + 1]), int(argv[i + 2]))
    sc, cam, gp, bg = setup_render(res=res, samples=samples)
    if out_ext:
        render_matched_exterior(sc, cam, out_ext)
    if out_int:
        render_interior_suite(sc, cam, gp, bg, out_int, do_eye=(not only_cut), do_cut=(not only_eye), eye_range=eye_range)


if __name__ == "__main__":
    main()
