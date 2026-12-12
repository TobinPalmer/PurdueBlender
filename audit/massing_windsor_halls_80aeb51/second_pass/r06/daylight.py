import bpy, sys, os
from mathutils import Vector

out = sys.argv[sys.argv.index("--") + 1]
s = bpy.context.scene
s.render.engine = "CYCLES"
s.cycles.samples = 24
s.cycles.use_denoising = True
s.render.resolution_x = 1000
s.render.resolution_y = 650
s.render.resolution_percentage = 100
s.world = bpy.data.worlds.new("Evidence sky")
s.world.use_nodes = True
s.world.node_tree.nodes.get("Background").inputs["Color"].default_value = (
    0.55,
    0.65,
    0.8,
    1,
)
s.world.node_tree.nodes.get("Background").inputs["Strength"].default_value = 0.8
camd = bpy.data.cameras.new("Evidence camera")
cam = bpy.data.objects.new("Evidence camera", camd)
s.collection.objects.link(cam)
s.camera = cam
camd.lens = 23
cam.location = (-11.5, 31.2, 1.9)
cam.rotation_euler = (
    (Vector((-12.5, 35.65, 2.0)) - cam.location).to_track_quat("-Z", "Y").to_euler()
)
s.render.filepath = os.path.join(out, "daylight_probe.png")
bpy.ops.render.render(write_still=True)
