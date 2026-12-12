"""Render above-grade elevations using a grade section in memory."""
import hashlib
import json
import math
from pathlib import Path
import sys

import bpy
import bmesh
from mathutils import Vector

args = sys.argv[sys.argv.index("--") + 1:]
out = Path(args[0])
group = args[1]
out.mkdir(parents=True, exist_ok=True)
scene = bpy.data.scenes["Building_hicks_library"]
bpy.context.window.scene = scene
camera_data = bpy.data.cameras.new("Hicks r06 evidence camera")
camera = bpy.data.objects.new("Hicks r06 evidence camera", camera_data)
scene.collection.objects.link(camera)
scene.camera = camera

world = bpy.data.worlds.new("Hicks r06 evidence world")
world.use_nodes = True
world.node_tree.nodes["Background"].inputs[0].default_value = (.64, .76, .92, 1)
world.node_tree.nodes["Background"].inputs[1].default_value = .42
scene.world = world

light_data = bpy.data.lights.new("Hicks r06 daylight", "SUN")
light = bpy.data.objects.new(light_data.name, light_data)
scene.collection.objects.link(light)
light.rotation_euler = Vector((-.60, -.78, -.89)).to_track_quat("-Z", "Y").to_euler()
light_data.energy = 2.6
light_data.angle = math.radians(7)

scene.render.engine = "CYCLES"
scene.cycles.samples = 7
scene.cycles.use_denoising = True
scene.cycles.transparent_max_bounces = 12
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = "PNG"
scene.render.image_settings.color_mode = "RGB"
scene.render.film_transparent = False
scene.view_settings.view_transform = "AgX"
scene.view_settings.exposure = 0
scene.render.threads_mode = "FIXED"
scene.render.threads = 8

if group == "exterior":
    # The earth plinth is useful section context, not a standing retaining wall.
    bpy.data.objects["HIKS_SP_Earth_Plinth"].hide_render = True
    for collection_name in ("04_Subterranean_Structure", "HIKS_2013_Study_Furnishing_Interpretation",
                            "HIKS_R2_2013_Furnishing_Details"):
        for ob in list(bpy.data.collections[collection_name].all_objects):
            ob.hide_render = True
    # Orthographic side cameras can see beneath the horizontal context plane.
    # Section intersecting meshes in world space, without saving the library.
    for obj in list(bpy.data.collections["Asset_hicks_library"].all_objects):
        if obj is None or obj.type != "MESH" or obj.hide_render or not obj.data.vertices:
            continue
        world_z = [(obj.matrix_world @ Vector(point)).z for point in obj.bound_box]
        if min(world_z) >= -.014:
            continue
        if max(world_z) <= -.014:
            obj.hide_render = True
            continue
        mesh = obj.data.copy()
        obj.data = mesh
        bm = bmesh.new()
        bm.from_mesh(mesh)
        plane_point = obj.matrix_world.inverted() @ Vector((0,0,-.014))
        plane_normal = (obj.matrix_world.to_3x3().transposed() @ Vector((0,0,1))).normalized()
        bmesh.ops.bisect_plane(bm, geom=[*bm.verts,*bm.edges,*bm.faces],
                              dist=1e-6, plane_co=plane_point, plane_no=plane_normal,
                              clear_inner=True)
        bm.to_mesh(mesh)
        bm.free()
    bpy.ops.mesh.primitive_plane_add(size=220, location=(0, 0, -.014))
    stage = bpy.context.object
    stage.name = "Hicks r06 review grade plane"
    earth = bpy.data.materials.new("Hicks r06 context neutral")
    earth.diffuse_color = (.15, .145, .128, 1)
    stage.data.materials.append(earth)
    eye = {
        "east": ((40, 0, 3.7), (0, 0, 1.85)),
        "west": ((-40, 0, 3.7), (0, 0, 1.85)),
        "north": ((0, 40, 3.7), (0, 0, 1.85)),
        "south": ((0, -40, 3.7), (0, 0, 1.85)),
        "northeast": ((36, 28, 13), (0, 0, 1.4)),
        "northwest": ((-36, 28, 13), (0, 0, 1.4)),
        "southeast": ((36, -28, 13), (0, 0, 1.4)),
        "southwest": ((-36, -28, 13), (0, 0, 1.4)),
        "roof": ((0, 0, 44), (0, 0, 0)),
    }
    views = {name: (p, q, "ORTHO", 45 if name == "roof" else 40) for name, (p, q) in eye.items()}
    views.update({
        "east_storefront": ((20.9, -1.4, 1.58), (12.35, 1.2, 1.60), "PERSP", 26),
        "west_entrance": ((-20.5, -1.22, 1.64), (-12.3, 1.2, 1.62), "PERSP", 25),
        "northeast_toe": ((18.4, 11.6, 2.05), (14.97, 7.45, .82), "PERSP", 26),
        "phys23": (None, None, "MATCH", 0),
    })
else:
    light.data.energy = .7
    # A neutral ceiling bounce is useful for the archival-film comparisons.
    for loc in ((-5.5, -.65, 2.79), (0, -.65, 2.8), (5.5, -.65, 2.79), (0, 3.6, 2.82),
                (-6.0, 2.6, -2.32), (0, 1.0, -2.20), (6.0, 2.6, -2.32)):
        bounce = bpy.data.lights.new("Hicks r06 review bounce", "AREA")
        bounce.energy = 70
        bounce.shape = "DISK"
        bounce.size = 2.2
        bounce_obj = bpy.data.objects.new(bounce.name, bounce)
        bounce_obj.location = loc
        scene.collection.objects.link(bounce_obj)
    views = {
        "foyer_east": ((.95, -.98, 1.57), (8.40, 1.90, 1.37), "PERSP", 24),
        "foyer_west": ((-.80, -.90, 1.57), (-8.45, 1.97, 1.39), "PERSP", 24),
        "bridge": ((.05, -.24, 1.55), (.05, 5.58, 1.40), "PERSP", 21),
        "east_stair_from_g": ((.85, 2.64, -3.73), (6.45, 3.12, -2.27), "PERSP", 19),
        "west_stair_from_1f": ((-.92, 4.62, 1.48), (-7.54, 3.56, -2.36), "PERSP", 24),
        "south_vestibule": ((.46, -5.96, 1.57), (0, -.30, 1.49), "PERSP", 21),
        "ground_entry": ((0, -4.8, -3.70), (0, 1.80, -3.84), "PERSP", 18),
    }

if group == "lower":
    views = {
        "ground_commons": ((-19,-9,-3.68),(-43,-14,-4.15),"PERSP",22),
        "ground_from_west": ((-54,-15,-3.66),(-23,-7,-4.14),"PERSP",24),
        "basement_stacks": ((-48.4,-17.1,-7.83),(-48.4,1.6,-7.93),"PERSP",22),
        "ground_plan": ((-9,0,64),(-9,.001,-5.304),"ORTHO",127),
        "basement_plan": ((-9,0,64),(-9,.001,-9.449),"ORTHO",137),
    }

metadata = {"asset_sha256": hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest(),
            "blender": bpy.app.version_string, "group": group, "grade_section_z": -.014, "views": {}, "samples": scene.cycles.samples}
if len(args) > 2:
    names = args[2].split(",")
    views = {name: views[name] for name in names}
for name, (pos, aim, projection, size) in views.items():
    scene.camera = camera
    if projection == "MATCH":
        scene.camera = bpy.data.objects["Cam_HIKS_08_PHYS23_NE_Match"]
        scene.render.resolution_x, scene.render.resolution_y = 924, 614
    else:
        camera.location = pos
        camera.rotation_euler = (Vector(aim) - camera.location).to_track_quat("-Z", "Y").to_euler()
        camera.data.type = projection
        camera.data.clip_start = .04
        if projection == "ORTHO":
            camera.data.ortho_scale = size
        else:
            camera.data.lens = size
        scene.render.resolution_x = 960
        scene.render.resolution_y = 720 if name == "roof" else 600
        if name in ("east", "west", "north", "south"):
            scene.render.resolution_y = 455
    if group == "lower" and name.endswith("_plan"):
        scene.render.resolution_x,scene.render.resolution_y=1240,640
    metadata["views"][name] = {
        "location": tuple(scene.camera.location), "aim": aim, "projection": projection,
        "size_or_lens": size, "resolution": (scene.render.resolution_x, scene.render.resolution_y)}
    if group == "lower":
        for ob in list(bpy.data.collections["Asset_hicks_library"].all_objects):
            if not ob or ob.type not in ("MESH","LIGHT"): continue
            if ob.name.startswith("HIKS_R06_"):
                ob.hide_render=("Basement" in ob.name) if name.startswith("ground") else ("Basement" not in ob.name)
                if name.endswith("_plan") and "Ceiling" in ob.name: ob.hide_render=True
            else:
                ob.hide_render=True
        if name.endswith("_plan"):
            camera.rotation_euler = (0,0,0)
            scene.render.resolution_x,scene.render.resolution_y=1240,640
    scene.render.filepath = str(out / f"{name}.png")
    bpy.ops.render.render(write_still=True)
    (out / "render_settings.json").write_text(json.dumps(metadata, indent=2) + "\n", encoding="utf-8")
