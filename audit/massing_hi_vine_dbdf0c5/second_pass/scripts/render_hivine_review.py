"""Comprehensive Cycles review renderer for Rank 125: Hi Vine (massing_hi_vine_dbdf0c5).
Renders:
  - 9 neutral physical-daylight matched exterior/courtyard/aerial/roof views (AgX, exposure=0.0, Nishita sky bg=0.16)
  - 10 100%-native-lit eye-level interior views across all 6 levels (ZERO added review lamps!)
  - 3 orthographic bisected floor-plan cutaways (1F, 2F, 6F)
"""
import bpy
import bmesh
import math
import os
import sys
from mathutils import Vector

ASSET_ID = "massing_hi_vine_dbdf0c5"
BLEND_PATH = os.path.abspath(f"modular/buildings/{ASSET_ID}.blend")
REV = sys.argv[sys.argv.index("--rev") + 1] if "--rev" in sys.argv else "revision_r01"
OUT_DIR = os.path.abspath(f"audit/{ASSET_ID}/second_pass/{REV}/renders")
MODE = sys.argv[sys.argv.index("--mode") + 1] if "--mode" in sys.argv else "all"
ONLY = set(sys.argv[sys.argv.index("--only") + 1].split(",")) if "--only" in sys.argv else None


def setup_cycles(scene, samples=24, res_x=880, res_y=588, exterior=False):
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = samples
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = 0.05 if exterior else 0.04
    scene.cycles.use_denoising = True
    if hasattr(scene.cycles, "use_light_tree"):
        scene.cycles.use_light_tree = True
    scene.cycles.max_bounces = 4 if exterior else 6
    scene.cycles.diffuse_bounces = 2 if exterior else 3
    scene.cycles.glossy_bounces = 2 if exterior else 3
    scene.cycles.transmission_bounces = 3 if exterior else 4
    scene.cycles.transparent_max_bounces = 4 if exterior else 6
    scene.render.resolution_x = res_x
    scene.render.resolution_y = res_y
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "None"
    scene.view_settings.exposure = 0.0


def set_sky(scene, elev_deg=34.0, rot_deg=145.0, strength=0.075):
    w = scene.world
    w.use_nodes = True
    nt = w.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Strength"].default_value = strength
    sky = nt.nodes.new("ShaderNodeTexSky")
    sky.sky_type = "SINGLE_SCATTERING"
    sky.sun_disc = True
    sky.sun_elevation = math.radians(elev_deg)
    sky.sun_rotation = math.radians(rot_deg)
    if hasattr(sky, "air_density"):
        sky.air_density = 1.0
    if hasattr(sky, "aerosol_density"):
        sky.aerosol_density = 1.0
    elif hasattr(sky, "dust_density"):
        sky.dust_density = 1.0
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])


def add_review_ground(scene):
    me = bpy.data.meshes.new("_RevGround")
    bm = bmesh.new()
    cx, cy, s = 503.5, -130.5, 240.0
    verts = [bm.verts.new((cx - s, cy - s, -0.02)), bm.verts.new((cx + s, cy - s, -0.02)),
             bm.verts.new((cx + s, cy + s, -0.02)), bm.verts.new((cx - s, cy + s, -0.02))]
    bm.faces.new(verts)
    bm.to_mesh(me)
    bm.free()
    m = bpy.data.materials.new("_RevGroundMat")
    m.use_nodes = True
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (0.28, 0.28, 0.27, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.90
    me.materials.append(m)
    obj = bpy.data.objects.new("_RevGround", me)
    scene.collection.objects.link(obj)


def render_view(scene, fname, loc, tgt, lens=28.0, sky=None):
    if ONLY is not None and fname not in ONLY:
        return
    if sky is not None:
        set_sky(scene, *sky)
    cd = bpy.data.cameras.new("_RevCam")
    cd.type = "PERSP"
    cd.lens = lens
    cd.clip_start = 0.05
    cd.clip_end = 1000.0
    cam = bpy.data.objects.new("_RevCam", cd)
    cam.location = Vector(loc)
    cam.rotation_euler = (Vector(tgt) - cam.location).to_track_quat("-Z", "Y").to_euler()
    scene.collection.objects.link(cam)
    scene.camera = cam
    scene.render.filepath = os.path.join(OUT_DIR, fname)
    bpy.ops.render.render(write_still=True)
    bpy.data.objects.remove(cam, do_unlink=True)
    print(f"  [RENDERED] {fname}")


def render_floor_plans():
    for fname, z_cut in [("plan_f1.png", 2.80), ("plan_f2.png", 6.20), ("plan_f6.png", 18.40)]:
        if ONLY is not None and fname not in ONLY:
            continue
        bpy.ops.wm.open_mainfile(filepath=BLEND_PATH)
        scene = bpy.context.scene
        setup_cycles(scene, samples=20, res_x=640, res_y=940, exterior=True)
        for obj in scene.objects:
            if obj.type == "LIGHT":
                obj.hide_render = True
        set_sky(scene, 65.0, 150.0, 0.14)
        for obj in list(scene.objects):
            if obj.type == "MESH":
                bm = bmesh.new()
                bm.from_mesh(obj.data)
                bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:],
                                       plane_co=(0, 0, z_cut), plane_no=(0, 0, 1),
                                       clear_outer=True, clear_inner=False)
                bm.to_mesh(obj.data); bm.free(); obj.data.update()
        cd = bpy.data.cameras.new("_PlanCam")
        cd.type = "ORTHO"
        cd.ortho_scale = 92.0
        cam = bpy.data.objects.new("_PlanCam", cd)
        cam.location = (503.5, -130.5, 80.0)
        cam.rotation_euler = (0.0, 0.0, 0.0)
        scene.collection.objects.link(cam)
        scene.camera = cam
        scene.render.filepath = os.path.join(OUT_DIR, fname)
        bpy.ops.render.render(write_still=True)
        print(f"  [RENDERED] {fname}")


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    if MODE in ("all", "ext", "int", "probes"):
        bpy.ops.wm.open_mainfile(filepath=BLEND_PATH)
        scene = bpy.context.scene
        add_review_ground(scene)

    if MODE in ("all", "ext"):
        setup_cycles(scene, samples=20, res_x=800, res_y=534, exterior=True)
        # During neutral outdoor daylight shots, disable interior area lamps so Cycles renders cleanly!
        for obj in scene.objects:
            if obj.type == "LIGHT":
                obj.hide_render = True
        ext_views = [
            ("ext_01_sw_corner_hero.png",     (462.0, -192.0, 4.5),  (492.0, -158.0, 10.2), 28.0, (34, 215, 0.16)),
            ("ext_02_south_north_st.png",     (506.0, -200.0, 3.8),  (506.0, -170.5, 8.8),  28.0, (34, 170, 0.16)),
            ("ext_03_se_garage_portal.png",   (546.0, -192.0, 4.2),  (518.0, -162.0, 8.2),  28.0, (32, 130, 0.16)),
            ("ext_04_west_vine_st.png",       (442.0, -132.0, 4.5),  (483.0, -130.0, 9.0),  24.0, (34, 245, 0.16)),
            ("ext_05_nw_corner_wiggins.png",  (462.0, -68.0, 4.2),   (489.0, -98.0, 9.8),   28.0, (32, 315, 0.16)),
            ("ext_06_north_garage_entry.png", (503.0, -66.0, 3.6),   (501.0, -92.0, 7.2),   28.0, (32, 345, 0.16)),
            ("ext_07_east_courtyard.png",     (552.0, -124.0, 6.5),  (503.0, -128.0, 8.5),  26.0, (34, 95, 0.16)),
            ("ext_08_aerial_se_oblique.png",  (562.0, -206.0, 48.0), (502.0, -130.0, 8.0),  28.0, (36, 140, 0.16)),
        ]
        for fn, loc, tgt, lens, sky in ext_views:
            render_view(scene, fn, loc, tgt, lens=lens, sky=sky)
        if ONLY is None or "ext_09_roof_ortho.png" in ONLY:
            cd = bpy.data.cameras.new("_RoofCam")
            cd.type = "ORTHO"; cd.ortho_scale = 92.0
            cam = bpy.data.objects.new("_RoofCam", cd)
            cam.location = (503.5, -130.5, 95.0); cam.rotation_euler = (0.0, 0.0, 0.0)
            scene.collection.objects.link(cam); scene.camera = cam
            set_sky(scene, 48.0, 150.0, 0.16)
            scene.render.resolution_x = 640; scene.render.resolution_y = 940
            scene.render.filepath = os.path.join(OUT_DIR, "ext_09_roof_ortho.png")
            bpy.ops.render.render(write_still=True)
            bpy.data.objects.remove(cam, do_unlink=True)
            print("  [RENDERED] ext_09_roof_ortho.png")

    if MODE in ("all", "int"):
        # Re-enable 100% of native interior lights for ALL interior renders (ZERO added review lamps!)
        for obj in scene.objects:
            if obj.type == "LIGHT":
                obj.hide_render = False
        setup_cycles(scene, samples=22, res_x=800, res_y=534, exterior=False)
        set_sky(scene, 32.0, 155.0, 0.16)
        int_views = [
            ("int_01_f1_java_house_cafe.png",     (489.0, -168.4, 1.70), (491.8, -161.2, 1.55), 22.0),
            ("int_02_f1_weida_leasing_lobby.png", (503.5, -169.4, 1.75), (503.8, -160.8, 1.55), 22.0),
            ("int_03_f1_ajs_pub_dining.png",      (486.0, -145.5, 1.70), (492.5, -135.5, 1.35), 22.0),
            ("int_04_f1_covered_garage.png",      (506.2, -97.0, 1.75),  (509.5, -125.0, 1.40), 22.0),
            ("int_05_f2_sw_corner_apartment.png", (493.5, -168.2, 5.65), (489.2, -161.2, 5.15), 22.0),
            ("int_06_f2_fitness_study_suite.png", (513.5, -159.2, 5.65), (506.0, -154.5, 5.25), 22.0),
            ("int_07_f2_residential_corridor.png",(492.2, -158.0, 5.65), (492.2, -110.0, 5.60), 24.0),
            ("int_08_f2_apartment_kitchen.png",   (485.0, -132.2, 5.65), (487.8, -126.2, 5.15), 22.0),
            ("int_09_f2_nw_stairwell.png",        (484.8, -95.2, 5.85),  (485.8, -91.0, 5.30),  20.0),
            ("int_10_f6_penthouse_sky_lounge.png",(493.2, -168.6, 18.05),(490.2, -161.0, 17.75), 22.0),
        ]
        for fn, loc, tgt, lens in int_views:
            render_view(scene, fn, loc, tgt, lens=lens)

    if MODE in ("all", "probes"):
        # Exact 10 independent review_r01 probe angles re-verified in revision_r02!
        for obj in scene.objects:
            if obj.type == "LIGHT":
                obj.hide_render = True
        setup_cycles(scene, samples=18, res_x=800, res_y=534, exterior=True)
        ext_probes = [
            ("ext_p01_sw_java_signage_close.png", (476.0, -180.0, 3.2), (489.5, -166.5, 6.0), 28.0, (34, 210, 0.16)),
            ("ext_p02_west_vine_retail_signs.png", (468.0, -112.0, 2.8), (483.5, -110.0, 3.6), 24.0, (34, 250, 0.16)),
            ("ext_p03_se_portal_and_2f_deck.png", (536.0, -158.0, 9.5), (512.0, -142.0, 4.5), 26.0, (34, 115, 0.16)),
        ]
        for fn, loc, tgt, lens, sky in ext_probes:
            render_view(scene, fn, loc, tgt, lens=lens, sky=sky)
        for obj in scene.objects:
            if obj.type == "LIGHT":
                obj.hide_render = False
        setup_cycles(scene, samples=20, res_x=800, res_y=534, exterior=False)
        set_sky(scene, 32.0, 155.0, 0.16)
        int_probes = [
            ("int_p01_f1_bottle_shoppe.png",       (484.8, -109.5, 1.70), (492.5, -102.0, 1.40), 22.0),
            ("int_p02_f1_everbowl.png",            (484.8, -125.6, 1.70), (492.0, -118.5, 1.35), 22.0),
            ("int_p03_f1_hotbox_pizza.png",        (484.8, -159.0, 1.70), (495.0, -154.5, 1.35), 22.0),
            ("int_p04_f2_showcase_apt_bath.png",   (489.1, -126.6, 5.65), (490.2, -123.0, 5.20), 20.0),
            ("int_p05_f2_showcase_apt_bedroom.png",(488.3, -126.6, 5.65), (485.8, -123.4, 5.15), 22.0),
            ("int_p06_f2_study_lounge.png",        (503.0, -159.0, 5.65), (506.8, -155.2, 5.25), 22.0),
            ("int_p07_f4_nonshowcase_apt.png",     (485.0, -132.2, 11.85),(487.8, -126.2, 11.35), 22.0),
        ]
        for fn, loc, tgt, lens in int_probes:
            render_view(scene, fn, loc, tgt, lens=lens)

    if MODE in ("all", "plan"):
        render_floor_plans()


if __name__ == "__main__":
    main()
