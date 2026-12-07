"""Matched-angle exterior + 100%-native eye-level interior + 4-level cutaway render harness
for Purdue Physics Building (PHYS, GIS FID 273).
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
    sc.view_settings.exposure = 1.2 if is_interior else -0.35

    w = bpy.data.worlds.new("PHYS_ReviewWorld")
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
    sun.rotation_euler = (math.radians(48), 0.0, math.radians(-25))
    return sc


def add_ground():
    bpy.ops.mesh.primitive_plane_add(size=480, location=(0, 0, -0.08))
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
    col = bpy.data.collections["Asset_physics_building"]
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
            # Matched to wiki_phys_2016_01.jpg (close-up of 3 glass-block columns, PHYSICS panel, 3 Art Deco hoods!)
            "match_ne_portal_closeup": (uvz(19.2, 56.0, 5.2), uvz(19.2, 25.2, 7.6), 34, None),
            # Matched to purdue_physics_facade_contact.jpg (full 19-bay 1941 NE frontage + NW addition edge!)
            "match_ne_front_full": (uvz(18.0, 82.0, 5.0), uvz(18.0, 25.2, 7.8), 28, None),
            # Matched to henneman_2019_phys.jpg & purdue_physics_event_2022.jpg (SE corner + MSEE skybridge + NE frontage!)
            "match_se_skybridge_hero": (uvz(82.0, 52.0, 3.8), uvz(32.0, 12.0, 7.2), 26, None),
            # Matched to wiki_phys_historic_77516.jpg (full 15-bay SE elevation + MSEE skybridge!)
            "match_se_full": (uvz(104.0, -2.0, 4.5), uvz(53.1, -2.0, 7.5), 28, None),
            # NW Armstrong side & NW ADA platform-lift vestibule + NE notch!
            "match_nw_corner": (uvz(-92.0, 56.0, 4.2), uvz(-38.0, 5.0, 8.0), 28, None),
            # SW Engineering Mall side (white canopy, loading dock, courtyard, PHYS 112/114 block!)
            "match_sw_mall_full": (uvz(-2.0, -88.0, 10.0), uvz(0.0, -10.0, 7.0), 26, None),
            # Hero elevated NE-SE oblique showing full multi-wing roof massing, penthouse & skybridge!
            "hero_oblique_ne": (uvz(82.0, 96.0, 50.0), uvz(-2.0, -2.0, 7.5), 32, None),
            # Hero elevated SW oblique showing PHYS 112/114 lower roof, courtyard, SW canopy & NW penthouse!
            "hero_oblique_sw": (uvz(-62.0, -98.0, 50.0), uvz(-2.0, -2.0, 7.5), 32, None),
            # Matched to aerial_world_imagery.png (top-down orthographic roof plan!)
            "match_aerial_roof": (uvz(2.0, -2.0, 160.0), uvz(2.0, -2.0, 0.0), 35, 152.0),
        }
        for nm, (loc, tgt, lens, ortho) in ext_views.items():
            out_fp = os.path.join(out_ext, nm + ".png")
            if os.path.exists(out_fp):
                continue
            sun = bpy.data.objects.get("RV_Sun")
            if nm in ("match_sw_mall_full", "match_nw_corner", "hero_oblique_sw"):
                sun.rotation_euler = (math.radians(48), 0.0, math.radians(155))
            else:
                sun.rotation_euler = (math.radians(48), 0.0, math.radians(-25))
            set_cam(sc, loc, tgt, lens=lens, ortho_scale=ortho)
            sc.render.filepath = out_fp
            bpy.ops.render.render(write_still=True)
            print("rendered exterior:", nm)

    if args.mode in ("all", "interior", "interior_a", "interior_b"):
        bpy.ops.wm.open_mainfile(filepath=blend_abs)
        sc = setup_scene(args.res, args.samples, is_interior=True)
        add_ground()
        int_views = [
            # 1. 1941 Art Deco Grand Lobby, Monumental Stair & 3 Soaring Glass-Block Columns!
            ("int_01_grand_lobby_glassblock", uvz(15.2, 13.8, 4.35), uvz(20.5, 24.5, 5.20), 21, 1.25),
            # 2. PHYS 112 Twin Tiered 269-Seat Lecture Hall (30-ft screen, chalkboards, Van de Graaff demo bench!)
            ("int_02_phys112_lecture_hall", uvz(17.5, -1.5, 7.35), uvz(22.2, -23.0, 4.40), 21, 1.30),
            # 3. PRIME Lab Ground-Floor Tandem Van de Graaff Accelerator Vault (giant ribbed red-orange tank!)
            ("int_03_primelab_accelerator", uvz(-29.5, 1.8, 1.48), uvz(-42.0, -4.2, 1.15), 21, 1.35),
            # 4. 1F Recessed Walnut Physics History Display Case & Glass-Front Student Commons!
            ("int_04_1f_commons_display", uvz(25.2, 13.8, 4.30), uvz(18.6, 8.2, 4.10), 21, 1.25),
            # 5. 2F Glazed Diagonal-Truss MSEE Pedestrian Skybridge!
            ("int_05_2f_msee_skybridge", uvz(53.2, 5.1, 8.40), uvz(68.5, 5.1, 8.30), 22, 1.15),
            # 6. 2F PHYS 290 Physics Help Center & PHYS 236 SPS Student Lounge!
            ("int_06_2f_help_center", uvz(11.8, 18.2, 8.40), uvz(-1.8, 21.5, 8.20), 22, 1.25),
            # 7. 1F NW Undergraduate Physics Optics & Laser Lab (ring mounts, He-Ne laser, whiteboard, spiral duct!)
            ("int_07_1f_nw_optics_lab", uvz(-52.8, 12.2, 4.30), uvz(-46.5, 16.5, 4.10), 22, 1.25),
            # 8. 3F Iconic True-to-Size CERN CMS Particle Detector Mural Gallery!
            ("int_08_3f_cms_mural_gallery", uvz(-3.2, 11.4, 12.75), uvz(3.2, 16.2, 12.75), 22, 1.20),
        ]
        if args.mode == "interior_a":
            int_views = int_views[:4]
        elif args.mode == "interior_b":
            int_views = int_views[4:]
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
            ("cutaway_01_ground_floor", 2.05),
            ("cutaway_02_first_floor", 5.95),
            ("cutaway_03_second_floor", 9.85),
            ("cutaway_04_third_floor", 13.65),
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
            set_cam(sc, uvz(2.0, -2.0, 160.0), uvz(2.0, -2.0, 0.0), ortho_scale=152.0)
            sc.render.filepath = out_fp
            bpy.ops.render.render(write_still=True)
            print("rendered cutaway:", nm)

    meta = {"asset_path": args.blend, "asset_sha256": digest, "res_x": args.res, "samples": args.samples, "mode": args.mode}
    json.dump(meta, open(os.path.join(args.out_base, "review_render_meta.json"), "w"), indent=2)


if __name__ == "__main__":
    main()
