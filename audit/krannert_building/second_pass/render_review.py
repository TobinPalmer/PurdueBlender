"""Matched-angle exterior + 100%-native eye-level interior + multi-level cutaway render harness
for Purdue Krannert Building (KRAN, GIS FID 54).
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
    sc.view_settings.exposure = 1.2 if is_interior else -0.35

    w = bpy.data.worlds.new("KRAN_ReviewWorld")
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
    sun.rotation_euler = (math.radians(46), 0.0, math.radians(-30))
    return sc


def add_ground():
    bpy.ops.mesh.primitive_plane_add(size=480, location=(0, 0, -0.02))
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


def clip_scene_at_z(z_cut):
    col = bpy.data.collections["Asset_krannert_building"]
    plane_co = Vector((0, 0, z_cut))
    plane_no = Vector((0, 0, 1))
    for ob in list(col.all_objects):
        if ob.type != "MESH":
            continue
        bm = bmesh.new()
        bm.from_mesh(ob.data)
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
    ap.add_argument("--samples", type=int, default=18)
    ap.add_argument("--mode", default="all", choices=["all", "exterior", "interior", "interior_a", "interior_b", "cutaway"])
    args = ap.parse_args(argv)

    blend_abs = os.path.abspath(args.blend)
    out_ext = os.path.abspath(os.path.join(args.out_base, "renders"))
    out_int = os.path.abspath(os.path.join(args.out_base, "renders_interior"))
    os.makedirs(out_ext, exist_ok=True)
    os.makedirs(out_int, exist_ok=True)
    digest = sha256(blend_abs)

    if args.mode in ("all", "exterior"):
        bpy.ops.wm.open_mainfile(filepath=blend_abs)
        sc = setup_scene(args.res, args.samples, is_interior=False)
        add_ground()
        ext_views = {
            # 1. Matched to Wikimedia Krannert_School_of_Management.JPG (16 vertical slots, red-brown granite base, canopy, white pierced screens, ribbed penthouse!)
            "match_north_wikimedia": ((18.0, 96.0, 4.8), (3.0, 17.3, 15.8), 28, None),
            # 2. Matched to krannert_current_exterior_purdue.jpg (NW oblique of State St & West faces!)
            "match_nw_purdue_events": ((-68.0, 74.0, 6.0), (0.0, 10.0, 16.0), 26, None),
            # 3. Close-up of North State Street Entry Canopy, Pierced White Screens & 1F Red-Brown Storefront!
            "match_north_canopy_closeup": ((12.0, 40.0, 3.0), (3.0, 18.5, 3.2), 30, None),
            # 4. Matched to source_page_0.png (East Grant St corner, DANIELS banner & 2F Glazed Rawls Skybridge!)
            "match_east_skybridge": ((74.0, 34.0, 5.5), (34.0, 7.0, 13.5), 28, None),
            # 5. South Courtyard, West L-Wing & 1-Story South Re-Entrant Covered Pavilion!
            "match_south_courtyard": ((46.0, -64.0, 7.5), (4.0, -8.0, 14.5), 26, None),
            # 6. West 10-Slot Tower & 1-Story SW Loading Dock Pavilion!
            "match_west_dock": ((-82.0, -34.0, 7.0), (-24.0, -6.0, 14.5), 26, None),
            # 7. Matched to krannert_aerial_1963_construction.jpg (elevated NE-SW oblique!)
            "hero_oblique_ne": ((76.0, 88.0, 56.0), (2.0, 2.0, 14.5), 32, None),
            # 8. Elevated SW oblique showing full L-tower, SW dock, South pavilion & L-shaped penthouse!
            "hero_oblique_sw": ((-74.0, -80.0, 54.0), (0.0, -4.0, 14.5), 32, None),
            # 9. Matched to Indiana 2023 orthophoto (top-down orthographic roof & footprint check!)
            "match_aerial_roof": ((1.5, 0.5, 165.0), (1.5, 0.5, 0.0), 35, 118.0),
        }
        for nm, (loc, tgt, lens, ortho) in ext_views.items():
            out_fp = os.path.join(out_ext, nm + ".png")
            if os.path.exists(out_fp):
                continue
            sun = bpy.data.objects.get("RV_Sun")
            if nm in ("match_south_courtyard", "match_west_dock", "hero_oblique_sw"):
                sun.rotation_euler = (math.radians(46), 0.0, math.radians(150))
            elif nm in ("match_nw_purdue_events",):
                sun.rotation_euler = (math.radians(46), 0.0, math.radians(-120))
            else:
                sun.rotation_euler = (math.radians(46), 0.0, math.radians(-28))
            set_cam(sc, loc, tgt, lens=lens, ortho_scale=ortho)
            sc.render.filepath = out_fp
            bpy.ops.render.render(write_still=True)
            print("rendered exterior:", nm)

    if args.mode in ("all", "interior", "interior_a", "interior_b"):
        bpy.ops.wm.open_mainfile(filepath=blend_abs)
        sc = setup_scene(args.res, args.samples, is_interior=True)
        add_ground()
        int_views = [
            # 1. 1F Krannert Drawing Room (KRAN 105) matching source_page_6.png: blue/lime booths, walnut-arm club chairs, white window bars!
            ("int_01_1f_drawing_room", (31.0, 13.8, 1.85), (15.0, 11.2, 1.35), 21, 1.25),
            # 2. 1F->2F Iconic Helical Grand Staircase rising from Drawing Room into Parrish Library (unobstructed!)
            ("int_02_1f_helical_stair", (8.8, 7.2, 1.75), (4.6, 0.2, 2.45), 21, 1.25),
            # 3. 1F/2F Double-Height Krannert Auditorium (KRAN 140/250): 10 burgundy tiers, oak baffles, solid stage wall!
            ("int_03_1f_krannert_auditorium", (-11.9, -5.6, 4.15), (-11.9, -19.5, 2.55), 21, 1.25),
            # 4. 2F Parrish Library (MEL) centerpiece: seamless serpentine winding oak study table + circular Info Desk 211!
            ("int_04_2f_parrish_winding_table", (-2.8, 14.2, 6.45), (12.5, 7.5, 5.75), 21, 1.25),
            # 5. 2F Parrish Library matching source_page_4.png: recessed oak bookstacks + oak/dark-leather lounge daybeds!
            ("int_05_2f_parrish_stacks_daybeds", (13.6, 8.2, 6.25), (20.8, 12.6, 5.55), 21, 1.25),
            # 6. 2F Bloomberg Financial Trading Lab (sleek dual monitors + clear lintel ticker)
            ("int_06_2f_bloomberg_lab", (-13.0, 6.2, 6.35), (-22.0, 13.5, 6.10), 21, 1.25),
            # 7. 2F Glazed Diagonal-Truss Rawls Hall Pedestrian Skybridge looking East toward sealed glazed EXIT bulkhead!
            ("int_07_2f_rawls_skybridge", (33.5, 6.7, 6.30), (40.8, 6.7, 6.20), 21, 1.15),
            # 8. 3F Tiered Curved-Oak Business Case-Study Classroom (KRAN 344) matching source_page_5.png!
            ("int_08_3f_case_study_classroom", (12.6, 14.8, 11.45), (1.6, 11.8, 10.25), 21, 1.25),
            # 9. 7F Dean's Executive Walnut Boardroom & Panoramic State Street Reception Hall!
            ("int_09_7f_executive_boardroom", (15.5, 14.8, 28.45), (3.5, 11.8, 27.95), 21, 1.20),
        ]
        if args.mode == "interior_a":
            int_views = int_views[:5]
        elif args.mode == "interior_b":
            int_views = int_views[5:]
        for nm, loc, tgt, lens, exp in int_views:
            out_fp = os.path.join(out_int, nm + ".png")
            if os.path.exists(out_fp):
                continue
            sc.view_settings.exposure = exp
            set_cam(sc, loc, tgt, lens=lens, clip_start=0.08)
            sc.render.filepath = out_fp
            bpy.ops.render.render(write_still=True)
            print("rendered interior:", nm)

    if args.mode in ("all", "cutaway"):
        cut_levels = [
            ("cutaway_01_1f_drawing_aud", 2.05),
            ("cutaway_02_2f_parrish_library", 6.65),
            ("cutaway_03_3f_case_classrooms", 11.10),
            ("cutaway_04_5f_faculty_suites", 19.90),
            ("cutaway_05_7f_executive_suite", 28.70),
        ]
        for nm, z_cut in cut_levels:
            out_fp = os.path.join(out_int, nm + ".png")
            if os.path.exists(out_fp):
                continue
            bpy.ops.wm.open_mainfile(filepath=blend_abs)
            sc = setup_scene(args.res, max(14, args.samples - 2), is_interior=False)
            sc.view_settings.exposure = -0.15
            add_ground()
            clip_scene_at_z(z_cut)
            set_cam(sc, (1.5, 0.5, 165.0), (1.5, 0.5, 0.0), ortho_scale=116.0)
            sc.render.filepath = out_fp
            bpy.ops.render.render(write_still=True)
            print("rendered cutaway:", nm)

    meta = {"asset_path": args.blend, "asset_sha256": digest, "res_x": args.res, "samples": args.samples, "mode": args.mode}
    json.dump(meta, open(os.path.join(args.out_base, "review_render_meta.json"), "w"), indent=2)


if __name__ == "__main__":
    main()
