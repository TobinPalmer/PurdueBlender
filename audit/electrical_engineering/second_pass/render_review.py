"""Matched-angle exterior + cutaway floor plan + eye-level interior render harness
for Electrical Engineering / Brown Family Hall (BHEE).

Usage:
  "/mnt/c/Program Files/Blender Foundation/Blender 5.3/blender.exe" \
      --background --threads 2 --python audit/electrical_engineering/second_pass/render_review.py < /dev/null -- \
      modular/buildings/electrical_engineering.blend audit/electrical_engineering/second_pass/revision_r01 --samples 20 --res 1000
"""
import argparse
import hashlib
import json
import math
import os
import sys
import bpy
import bmesh
from mathutils import Vector

ANG_U = math.radians(-50.80)
UX, UY = math.cos(ANG_U), math.sin(ANG_U)
VX, VY = -UY, UX


def uvz(u, v, z):
    return Vector((u * UX + v * VX, u * UY + v * VY, z))


def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def setup_scene(res_x, samples, is_interior=False):
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.samples = samples
    sc.cycles.use_denoising = True
    try:
        sc.cycles.denoiser = "OPENIMAGEDENOISE"
    except Exception:
        pass
    sc.cycles.max_bounces = 5 if is_interior else 4
    sc.cycles.diffuse_bounces = 2
    sc.cycles.transmission_bounces = 4
    sc.cycles.transparent_max_bounces = 6
    sc.render.resolution_x = res_x
    sc.render.resolution_y = int(res_x * 0.62)
    sc.render.film_transparent = False
    sc.view_settings.view_transform = "Standard"
    sc.view_settings.look = "None"
    sc.view_settings.exposure = 0.25 if is_interior else -0.35

    w = bpy.data.worlds.new("BHEE_ReviewWorld")
    w.use_nodes = True
    nt = w.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs[0].default_value = (0.64, 0.74, 0.88, 1.0)
    bg.inputs[1].default_value = 0.85 if is_interior else 0.65
    out = nt.nodes.new("ShaderNodeOutputWorld")
    nt.links.new(bg.outputs[0], out.inputs[0])
    sc.world = w

    for o in list(bpy.data.objects):
        if o.name.startswith("RV_"):
            bpy.data.objects.remove(o, do_unlink=True)

    sun_d = bpy.data.lights.new("RV_Sun", "SUN")
    sun_d.energy = 3.0
    sun_d.angle = math.radians(1.8)
    sun = bpy.data.objects.new("RV_Sun", sun_d)
    sc.collection.objects.link(sun)
    # Sun coming from South-East-East high elevation so NE & SE & SW facades all show strong relief!
    sun.rotation_euler = (math.radians(48), 0.0, math.radians(-25))
    return sc


def add_ground():
    bpy.ops.mesh.primitive_plane_add(size=420, location=(0, 0, -0.08))
    g = bpy.context.active_object
    g.name = "RV_Ground"
    m = bpy.data.materials.new("RV_GroundMat")
    m.use_nodes = True
    m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.31, 0.32, 0.29, 1.0)
    m.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.9
    g.data.materials.append(m)


def set_cam(sc, loc, target, lens=30, ortho_scale=None, clip_start=0.1):
    for o in list(bpy.data.objects):
        if o.name.startswith("RV_Cam"):
            bpy.data.objects.remove(o, do_unlink=True)
    cd = bpy.data.cameras.new("RV_Cam")
    cd.lens = lens
    cd.clip_start = clip_start
    cd.clip_end = 5000.0
    if ortho_scale is not None:
        cd.type = "ORTHO"
        cd.ortho_scale = ortho_scale
    c = bpy.data.objects.new("RV_Cam", cd)
    sc.collection.objects.link(c)
    c.location = Vector(loc)
    d = Vector(target) - Vector(loc)
    c.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    sc.camera = c
    return c


def add_interior_fill_light(sc, name, loc_uvz, energy=180.0, size=3.5):
    ld = bpy.data.lights.new("RV_" + name, "AREA")
    ld.energy = energy
    ld.shape = "RECTANGLE"
    ld.size = size
    ld.size_y = size
    ld.color = (1.0, 0.97, 0.92)
    lo = bpy.data.objects.new("RV_" + name, ld)
    sc.collection.objects.link(lo)
    lo.location = loc_uvz
    return lo


def clip_scene_at_z(z_cut):
    """Clip all building meshes in-memory at Z <= z_cut for clean orthographic floor-plan cutaways."""
    col = bpy.data.collections["Asset_electrical_engineering"]
    plane_co = Vector((0, 0, z_cut))
    plane_no = Vector((0, 0, 1))
    for ob in list(col.all_objects):
        if ob.type != "MESH":
            continue
        bm = bmesh.new()
        bm.from_mesh(ob.data)
        # Transform to world if needed (objects are parented to identity AssetRoot)
        geom = list(bm.verts) + list(bm.edges) + list(bm.faces)
        bmesh.ops.bisect_plane(bm, geom=geom, plane_co=plane_co, plane_no=plane_no,
                               clear_outer=True, clear_inner=False)
        bm.to_mesh(ob.data)
        bm.free()
        ob.data.update()


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    ap = argparse.ArgumentParser()
    ap.add_argument("blend")
    ap.add_argument("out_base")
    ap.add_argument("--res", type=int, default=1000)
    ap.add_argument("--samples", type=int, default=20)
    ap.add_argument("--mode", default="all", choices=["all", "exterior", "interior", "cutaway"])
    args = ap.parse_args(argv)

    blend_abs = os.path.abspath(args.blend)
    out_ext = os.path.abspath(os.path.join(args.out_base, "renders"))
    out_int = os.path.abspath(os.path.join(args.out_base, "renders_interior"))
    os.makedirs(out_ext, exist_ok=True)
    os.makedirs(out_int, exist_ok=True)
    digest = sha256(blend_abs)

    # 1. MATCHED-ANGLE EXTERIOR VIEWS
    if args.mode in ("all", "exterior"):
        bpy.ops.wm.open_mainfile(filepath=blend_abs)
        sc = setup_scene(args.res, args.samples, is_interior=False)
        add_ground()

        ext_views = {
            # Matched to purdue_front_2025.jpg (close-up on 3 portals, signage & lowered C1-C3!)
            "match_ne_front_closeup": (uvz(-9.8, 56.5, 6.5), uvz(-9.8, 34.9, 8.2), 36, None),
            # Matched to streetview_northeast_front_2025.png (full 19-bay NE Northwestern Ave facade!)
            "match_ne_front_full": (uvz(-8.0, 82.0, 5.5), uvz(-9.8, 34.9, 8.5), 28, None),
            # Matched to msktd_2019_hero.jpg & streetview_southeast_entry_gap_2025.png (SE flank + 3-arch connector!)
            "match_se_connector_hero": (uvz(30.5, 29.0, 2.2), uvz(24.0, 6.0, 7.2), 24, None),
            # Matched to msktd_2019_09.jpg (3-arch connector + Duncan NW/NE flanks)
            "match_conn_3arch": (uvz(28.5, 16.5, 2.0), uvz(32.5, -1.0, 5.5), 24, None),
            # Matched to msktd_2019_10.jpg (Duncan SE High Voltage Lab facade + pediment portal!)
            "match_duncan_se": (uvz(78.0, 4.0, 3.2), uvz(54.1, 4.0, 6.8), 28, None),
            # Matched to streetview_south_service_2017.png (SW service side: SE wing, connector canopy FID 109, Duncan SW!)
            "match_sw_service": (uvz(27.0, -55.0, 3.0), uvz(32.0, -14.8, 7.2), 26, None),
            # Matched to streetview_northwest_corner_2025.png (NW corner + skybridge stub + NE facade)
            "match_nw_corner": (uvz(-72.0, 62.0, 3.5), uvz(-25.0, 20.0, 8.5), 26, None),
            # Full SW campus side overview (2-story lab bar + alcoves + wings)
            "match_sw_campus_full": (uvz(-10.0, -78.0, 12.0), uvz(0.0, -12.0, 7.5), 28, None),
            # Elevated NE-SE hero oblique showing full massing, hipped red tile roofs, connector & Duncan!
            "hero_oblique_east": (uvz(78.0, 85.0, 42.0), uvz(5.0, 5.0, 7.0), 32, None),
            # Matched to aerial_world_imagery.png (top-down orthographic roof plan!)
            "match_aerial_roof": (uvz(5.0, 5.0, 140.0), uvz(5.0, 5.0, 0.0), 35, 118.0),
        }

        for nm, (loc, tgt, lens, ortho) in ext_views.items():
            out_fp = os.path.join(out_ext, nm + ".png")
            if os.path.exists(out_fp):
                print("skipping existing exterior:", nm)
                continue
            # Adjust sun for SW/NW views so no facade is stuck in deep shadow during inspection
            sun = bpy.data.objects.get("RV_Sun")
            if nm in ("match_sw_service", "match_sw_campus_full", "match_nw_corner"):
                sun.rotation_euler = (math.radians(48), 0.0, math.radians(155))
            else:
                sun.rotation_euler = (math.radians(48), 0.0, math.radians(-25))
            set_cam(sc, loc, tgt, lens=lens, ortho_scale=ortho)
            sc.render.filepath = out_fp
            bpy.ops.render.render(write_still=True)
            print("rendered exterior:", nm)

    # 2. WELL-LIT EYE-LEVEL INTERIOR PERSPECTIVES (native asset lighting only — no fake fill lights!)
    if args.mode in ("all", "interior"):
        bpy.ops.wm.open_mainfile(filepath=blend_abs)
        sc = setup_scene(args.res, args.samples, is_interior=True)
        sc.view_settings.exposure = 1.2
        add_ground()

        int_views = [
            # 1. Main Grand Lobby, 4-Story Open Terrazzo Staircase & Illuminated Alumni Wall!
            ("int_01_grand_lobby_stairs",
             uvz(-4.3, 24.4, 1.75), uvz(-12.3, 31.4, 3.2), 21, 1.2),
            # 2. First Floor Signature Gold-Origami Ceiling & Teal-Wall Student Teaming Lounge (msktd_2025_02!)
            ("int_02_1f_gold_teaming_lounge",
             uvz(-3.5, 28.8, 5.15), uvz(12.5, 31.8, 5.55), 21, 1.3),
            # 3. Ground Floor Green-Wall Student Collaboration Lounge (interior1.jpg!)
            ("int_03_g_green_collab_lounge",
             uvz(-3.2, 29.0, 1.65), uvz(13.8, 31.5, 1.65), 22, 1.3),
            # 4. Renovated First Floor ECE Instructional Lab (benches, scopes, magenta/navy columns, white ducts!)
            ("int_04_1f_ece_instructional_lab",
             uvz(-25.0, -14.2, 5.15), uvz(-2.0, -14.8, 5.0), 22, 1.2),
            # 5. Double-Height Curved Tiered Lecture Hall EE 129 (msktd_2019_04!)
            ("int_05_ee129_lecture_hall",
             uvz(-18.5, 15.5, 5.1), uvz(-9.8, -4.5, 2.2), 22, 1.3),
            # 6. First Floor Renovated White Corridor, Glass-Front Labs & Display Case (msktd_2025_03/08!)
            ("int_06_1f_corridor_display",
             uvz(-32.0, 25.0, 5.15), uvz(-12.0, 26.2, 5.15), 24, 1.3),
            # 7. 3-Arch Connector Ground Lobby looking toward arches & glass vestibule (msktd_2019_01!)
            ("int_07_connector_3arch_lobby",
             uvz(25.2, -9.5, 1.65), uvz(30.5, -1.0, 1.75), 22, 1.2),
            # 8. Duncan Annex 2-Story Overlook Atrium & ECN Suite (msktd_2019_08!)
            ("int_08_duncan_2f_atrium_overlook",
             uvz(37.2, -2.5, 9.9), uvz(44.5, 10.0, 8.6), 22, 1.2),
            # 9. Ground Brick & Glass-Block SE Corridor (verifier spot-check!)
            ("int_09_g_brick_corridor",
             uvz(11.2, -3.5, 1.65), uvz(8.6, 11.5, 1.65), 24, 1.3),
            # 10. 2F NW Office Suite (verifier non-hero spot-check!)
            ("int_10_2f_nw_suite",
             uvz(-37.8, 0.2, 9.35), uvz(-39.2, 8.2, 9.25), 24, 1.3),
        ]

        for nm, loc, tgt, lens, exp in int_views:
            out_fp = os.path.join(out_int, nm + ".png")
            if os.path.exists(out_fp):
                print("skipping existing interior:", nm)
                continue
            sc.view_settings.exposure = exp
            set_cam(sc, loc, tgt, lens=lens, clip_start=0.08)
            sc.render.filepath = out_fp
            bpy.ops.render.render(write_still=True)
            print("rendered interior:", nm)

    # 3. CUTAWAY FLOOR PLANS PER LEVEL (Ground, 1st, 2nd, 3rd)
    if args.mode in ("all", "cutaway"):
        cut_levels = [
            ("cutaway_01_ground_floor", 2.35),
            ("cutaway_02_first_floor", 6.25),
            ("cutaway_03_second_floor", 10.45),
            ("cutaway_04_third_floor", 14.20),
        ]
        for nm, z_cut in cut_levels:
            out_fp = os.path.join(out_int, nm + ".png")
            if os.path.exists(out_fp):
                print("skipping existing cutaway:", nm)
                continue
            bpy.ops.wm.open_mainfile(filepath=blend_abs)
            sc = setup_scene(args.res, max(16, args.samples - 4), is_interior=False)
            sc.view_settings.exposure = -0.15
            add_ground()
            clip_scene_at_z(z_cut)
            # Top-down orthographic cutaway plan view (full footprint incl. Duncan Annex & NW corner!)
            set_cam(sc, uvz(5.0, 4.0, 140.0), uvz(5.0, 4.0, 0.0), ortho_scale=136.0)
            sc.render.filepath = out_fp
            bpy.ops.render.render(write_still=True)
            print("rendered cutaway:", nm)

    meta = {
        "asset_path": args.blend,
        "asset_sha256": digest,
        "res_x": args.res,
        "samples": args.samples,
        "mode": args.mode,
    }
    json.dump(meta, open(os.path.join(args.out_base, "review_render_meta.json"), "w"), indent=2)


if __name__ == "__main__":
    main()
