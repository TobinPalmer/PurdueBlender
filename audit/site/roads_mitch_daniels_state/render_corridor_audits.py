#!/usr/bin/env python3
"""Render comprehensive multi-angle audit suite from exact saved roads_mitch_daniels_state.blend.

Produces 8 crisp 1920x1080 EEVEE Next renders into audit/site/roads_mitch_daniels_state/:
  01_overview_corridor_topdown.png
  02_eyelevel_grant_mitch_daniels.png
  03_eyelevel_university_mitch_daniels.png
  04_eyelevel_jischke_mitch_daniels.png
  05_eyelevel_chauncey_village.png
  06_closeup_curb_crosswalk_signal.png
  07_closeup_median_cycletrack_shelter.png
  08_stitch_check_grant_state.png (with linked roads_central_ns for cross-corridor seam check)
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import bmesh
import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[3]
ROAD_BLEND = ROOT / "modular" / "site" / "roads" / "roads_mitch_daniels_state.blend"
CENTRAL_NS_BLEND = ROOT / "modular" / "site" / "roads" / "roads_central_ns.blend"
MASK_PATH = ROOT / "research" / "campus_environment" / "building_footprints_mask.json"
AUDIT_DIR = Path(__file__).resolve().parent
AUDIT_DIR.mkdir(parents=True, exist_ok=True)


def look_at(cam, target):
    cam.rotation_euler = (Vector(target) - cam.location).to_track_quat("-Z", "Y").to_euler()


def setup_scene(scene):
    scene.render.engine = "BLENDER_EEVEE"
    scene.eevee.taa_render_samples = 40
    scene.eevee.use_raytracing = True
    scene.eevee.use_shadows = True
    scene.render.resolution_x = 1920
    scene.render.resolution_y = 1080
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.film_transparent = False
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Medium High Contrast"
    scene.view_settings.exposure = 0.05

    # Clean daylight sky
    world = bpy.data.worlds.new("Audit_Daylight")
    if world.node_tree is None:
        world.use_nodes = True
    wn = world.node_tree.nodes
    wl = world.node_tree.links
    wn.clear()
    out = wn.new("ShaderNodeOutputWorld")
    bg = wn.new("ShaderNodeBackground")
    sky = wn.new("ShaderNodeTexSky")
    sky.sky_type = "HOSEK_WILKIE"
    sky.sun_elevation = math.radians(42)
    sky.sun_rotation = math.radians(225)
    sky.sun_disc = True
    sky.sun_intensity = 1.25
    sky.air_density = 1.1
    bg.inputs["Strength"].default_value = 0.95
    wl.new(sky.outputs["Color"], bg.inputs["Color"])
    wl.new(bg.outputs["Background"], out.inputs["Surface"])
    scene.world = world

    sun_d = bpy.data.lights.new("Sun_Main", "SUN")
    sun_d.energy = 3.4
    sun_d.angle = math.radians(1.8)
    sun_d.color = (1.0, 0.975, 0.935)
    sun = bpy.data.objects.new("Sun_Main", sun_d)
    scene.collection.objects.link(sun)
    sun.rotation_euler = (math.radians(48), math.radians(-10), math.radians(-42))

    fill_d = bpy.data.lights.new("Sky_Fill", "SUN")
    fill_d.energy = 0.65
    fill_d.angle = math.radians(45)
    fill_d.color = (0.76, 0.85, 1.0)
    fill_d.use_shadow = False
    fill = bpy.data.objects.new("Sky_Fill", fill_d)
    scene.collection.objects.link(fill)
    fill.rotation_euler = (math.radians(25), math.radians(15), math.radians(130))


def add_context_ground_and_building_footprints(scene):
    """Add subtle matte ground plane (-0.025m) & crisp light-tan building massing footprints for spatial orientation."""
    ctx_col = bpy.data.collections.new("Audit_Context")
    scene.collection.children.link(ctx_col)

    # Neutral matte campus subgrade plane strictly below road gutter (-0.025m)
    g_mat = bpy.data.materials.new("Audit_Ground")
    bs = g_mat.node_tree.nodes.get("Principled BSDF")
    bs.inputs["Base Color"].default_value = (0.14, 0.21, 0.09, 1.0)
    bs.inputs["Roughness"].default_value = 0.92
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=2400.0)
    bmesh.ops.translate(bm, vec=(200.0, -200.0, -0.025), verts=bm.verts)
    g_mesh = bpy.data.meshes.new("Audit_Ground_Mesh")
    bm.to_mesh(g_mesh)
    bm.free()
    g_mesh.materials.append(g_mat)
    ctx_col.objects.link(bpy.data.objects.new("Audit_Ground", g_mesh))

    # Extrude clean 10m context massing prisms from building_footprints_mask.json
    # (proves visually that ZERO road/curb/prop clips any building footprint!)
    b_mat = bpy.data.materials.new("Audit_Building_Context")
    bs2 = b_mat.node_tree.nodes.get("Principled BSDF")
    bs2.inputs["Base Color"].default_value = (0.48, 0.42, 0.36, 1.0)
    bs2.inputs["Roughness"].default_value = 0.86

    mask = json.loads(MASK_PATH.read_text(encoding="utf-8"))
    bm_b = bmesh.new()
    for b in mask["buildings"]:
        if not b.get("in_campus_bounds", True):
            continue
        poly = b["polygon_xy_m"]
        if len(poly) < 3:
            continue
        # Simple extruded shell (only buildings near corridor Y in [-1150, 500])
        bb = b["footprint_bbox_xy_m"]
        if bb[3] < -1150 or bb[2] > 500:
            continue
        h = 11.0
        bot = [bm_b.verts.new((p[0], p[1], -0.02)) for p in poly]
        top = [bm_b.verts.new((p[0], p[1], h)) for p in poly]
        n = len(poly)
        for i in range(n):
            j = (i + 1) % n
            try:
                bm_b.faces.new((bot[i], bot[j], top[j], top[i]))
            except ValueError:
                pass
        try:
            bm_b.faces.new(tuple(top))
        except ValueError:
            pass
    bmesh.ops.recalc_face_normals(bm_b, faces=bm_b.faces)
    b_mesh = bpy.data.meshes.new("Audit_Building_Massing_Mesh")
    bm_b.to_mesh(b_mesh)
    bm_b.free()
    b_mesh.materials.append(b_mat)
    b_obj = bpy.data.objects.new("Audit_Building_Massing", b_mesh)
    ctx_col.objects.link(b_obj)
    return b_obj


def render_view(scene, cam, name, loc, target, lens=32.0, ortho_scale=None, res=(1920, 1080)):
    scene.render.resolution_x, scene.render.resolution_y = res
    cam.location = Vector(loc)
    look_at(cam, target)
    if ortho_scale is not None:
        cam.data.type = "ORTHO"
        cam.data.ortho_scale = ortho_scale
    else:
        cam.data.type = "PERSP"
        cam.data.lens = lens
    out_path = AUDIT_DIR / name
    scene.render.filepath = str(out_path)
    bpy.ops.render.render(write_still=True)
    print(f"RENDERED: {out_path}", flush=True)


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    setup_scene(scene)

    # Link our exact saved corridor blend!
    with bpy.data.libraries.load(str(ROAD_BLEND), link=True) as (src, dst):
        dst.collections = ["Roads_Mitch_Daniels_State"]
    road_col = dst.collections[0]
    scene.collection.children.link(road_col)

    bldg_ctx = add_context_ground_and_building_footprints(scene)

    cam_d = bpy.data.cameras.new("Audit_Cam")
    cam_d.clip_start = 0.2
    cam_d.clip_end = 5000.0
    cam = bpy.data.objects.new("Audit_Cam", cam_d)
    scene.collection.objects.link(cam)
    scene.camera = cam

    # 1. Top-down orthographic overview of full Mitch Daniels / State St / Chauncey / River Rd corridor
    render_view(
        scene, cam, "01_overview_corridor_topdown.png",
        loc=(100.0, -320.0, 1500.0), target=(100.0, -320.0, 0.0),
        ortho_scale=3250.0, res=(2048, 1280),
    )

    # 2. Eye-level: Grant St & Mitch Daniels Blvd / W State St gateway (283.6, -379.5) looking WSW
    render_view(
        scene, cam, "02_eyelevel_grant_mitch_daniels.png",
        loc=(322.0, -379.5, 3.2), target=(255.0, -381.0, 1.8), lens=28.0,
    )

    # 3. Eye-level: University St & Mitch Daniels Blvd (-250.0, -364.0) looking ESE along boulevard median & cycle track
    render_view(
        scene, cam, "03_eyelevel_university_mitch_daniels.png",
        loc=(-292.0, -356.0, 3.4), target=(-215.0, -369.0, 1.5), lens=28.0,
    )

    # 4. Eye-level: Martin Jischke Dr & Mitch Daniels Blvd (-681.5, -350.2) looking W toward First Street Towers shelter
    render_view(
        scene, cam, "04_eyelevel_jischke_mitch_daniels.png",
        loc=(-642.0, -342.0, 3.5), target=(-730.0, -352.0, 1.6), lens=28.0,
    )

    # 5. Eye-level: Chauncey Village / Northwestern & W State St (475.3, -392.0) looking SE down State St Hill
    render_view(
        scene, cam, "05_eyelevel_chauncey_village.png",
        loc=(438.0, -384.0, 3.6), target=(535.0, -430.0, 1.5), lens=28.0,
    )

    # 6. Close-up: Corner curb fillet, ADA curb ramp, continental crosswalk, storm grate & signal pole (Grant & Mitch Daniels)
    render_view(
        scene, cam, "06_closeup_curb_crosswalk_signal.png",
        loc=(295.5, -384.5, 2.8), target=(271.5, -372.5, 1.4), lens=32.0,
    )

    # 7. Close-up: Raised brick-nosed landscaped median, twin-arm LED, protected south cycle track & Lilly Hall CityBus shelter (front!)
    render_view(
        scene, cam, "07_closeup_median_cycletrack_shelter.png",
        loc=(-286.0, -352.0, 3.6), target=(-306.0, -374.0, 1.1), lens=30.0,
    )

    # 8. Cross-corridor stitch verification linking roads_central_ns.blend at Grant & State / University & Mitch Daniels!
    if CENTRAL_NS_BLEND.is_file():
        with bpy.data.libraries.load(str(CENTRAL_NS_BLEND), link=True) as (src, dst):
            if "Roads_Central_NS" in src.collections:
                dst.collections = ["Roads_Central_NS"]
        if dst.collections:
            scene.collection.children.link(dst.collections[0])
            render_view(
                scene, cam, "08_stitch_check_grant_state.png",
                loc=(318.0, -432.0, 38.0), target=(278.0, -375.0, 0.0), lens=32.0,
            )

    print("ALL_ROAD_AUDITS_DONE", flush=True)
    # Also copy fresh renders to worker brain folder for Screenshot: reporting
    import shutil
    brain_dir = Path("/home/tobin/.t3/userdata/providers/antigravity/7be9b928ae8cba283f02640839db79b9ad29c4740201527659e873129d9e1991/antigravity-acp/brain/c32f2f37-7c3c-48a5-82f9-d4c1d5de9d71")
    if brain_dir.is_dir():
        for png in sorted(AUDIT_DIR.glob("0*.png")):
            shutil.copy2(png, brain_dir / png.name)


if __name__ == "__main__":
    main()
