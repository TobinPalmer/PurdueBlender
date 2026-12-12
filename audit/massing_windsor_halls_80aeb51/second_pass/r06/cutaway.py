"""Render temporary geometry cuts without saving the source file."""

import bpy, bmesh, sys, os
from mathutils import Vector

out = sys.argv[sys.argv.index("--") + 1]
scene = bpy.context.scene
keep = {
    "Windsor_Exterior_Shell",
    "Windsor_Interior_Walls_Floors",
    "Windsor_Interior_Furniture",
    "Windsor_Glazing",
    "R05_Dining_Photo_Informed",
}
for o in bpy.data.objects:
    if o.type in {"MESH", "LIGHT", "CURVE"}:
        o.hide_render = o.name not in keep
    if o.type == "MESH" and o.name in keep:
        o.data = o.data.copy()
        bm = bmesh.new()
        bm.from_mesh(o.data)
        for co, no in [
            ((-16, 0, 0), (1, 0, 0)),
            ((19.25, 0, 0), (-1, 0, 0)),
            ((0, 26.2, 0), (0, 1, 0)),
            ((0, 36.1, 0), (0, -1, 0)),
        ]:
            geom = list(bm.verts) + list(bm.edges) + list(bm.faces)
            if geom:
                bmesh.ops.bisect_plane(
                    bm,
                    geom=geom,
                    dist=0.00001,
                    plane_co=co,
                    plane_no=no,
                    clear_inner=True,
                    clear_outer=False,
                )
        bm.to_mesh(o.data)
        bm.free()
scene.render.engine = "BLENDER_WORKBENCH"
scene.display.shading.light = "STUDIO"
scene.display.shading.color_type = "MATERIAL"
scene.display.shading.show_shadows = True
scene.display.shading.show_cavity = True
scene.render.resolution_x = 1500
scene.render.resolution_y = 900
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = "PNG"
scene.render.film_transparent = False
camdata = bpy.data.cameras.new("CUT_CAMERA")
cam = bpy.data.objects.new("CUT_CAMERA", camdata)
scene.collection.objects.link(cam)
scene.camera = cam
camdata.type = "ORTHO"
for name, loc, target, scale in [
    ("upper_lobby", (9, -40, 21), (3, 30, 5.0), 43),
    ("upper_close", (27, -10, 15), (12, 30, 6.5), 24),
]:
    cam.location = loc
    cam.rotation_euler = (
        (Vector(target) - cam.location).to_track_quat("-Z", "Y").to_euler()
    )
    camdata.ortho_scale = scale
    scene.render.filepath = os.path.join(out, name + ".png")
    bpy.ops.render.render(write_still=True)
