import bpy, math, os, json, sys
from mathutils import Vector

s = bpy.context.scene
label = "baseline" if "baseline.blend" in bpy.data.filepath else "candidate"
out = os.path.abspath(sys.argv[sys.argv.index("--") + 1])
os.makedirs(out, exist_ok=True)
s.render.engine = "CYCLES"
s.cycles.samples = 16
s.cycles.use_denoising = True
s.render.resolution_x = 960
s.render.resolution_y = 640
s.render.resolution_percentage = 100
s.render.image_settings.file_format = "PNG"
s.world = bpy.data.worlds.new("ReviewWorld")
s.world.use_nodes = True
s.world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.8, 0.85, 1, 1)
s.world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.8
s.view_settings.view_transform = "AgX"


def point(o, t):
    o.rotation_euler = (Vector(t) - o.location).to_track_quat("-Z", "Y").to_euler()


def light(name, typ, loc, power, target, size=1):
    d = bpy.data.lights.new(name, typ)
    d.energy = power
    if typ == "AREA":
        d.shape = "DISK"
        d.size = size
    o = bpy.data.objects.new(name, d)
    s.collection.objects.link(o)
    o.location = loc
    point(o, target)


light("ReviewSun", "SUN", (-80, -90, 100), 2, (-20, -10, 0))
light("ReviewInterior", "AREA", (-19, -5, 11.5), 400, (-19, -5, 5), 10)
d = bpy.data.cameras.new("ReviewCam")
cam = bpy.data.objects.new("ReviewCam", d)
s.collection.objects.link(cam)
s.camera = cam
views = {
    "probe_nw": {"camera": (-75, 55, 12), "target": (-25, -5, 8), "lens_mm": 38},
    "probe_e": {"camera": (40, -65, 12), "target": (-20, -5, 8), "lens_mm": 38},
    "probe_ne": {"camera": (30, 55, 12), "target": (-20, -5, 8), "lens_mm": 38},
}
for n, v in views.items():
    cam.location = v["camera"]
    point(cam, v["target"])
    d.lens = v["lens_mm"]
    s.render.filepath = os.path.join(out, label + "_" + n + ".png")
    bpy.ops.render.render(write_still=True)
with open(os.path.join(out, label + "_camera.json"), "w") as f:
    json.dump(
        {
            "views": views,
            "resolution": [960, 640],
            "samples": 16,
            "engine": "CYCLES",
            "world_strength": 0.8,
            "sun_energy": 2,
            "area_energy": 400,
            "area_position": [-19, -5, 11.5],
            "view_transform": "AgX",
            "note": "Approximate photo analogues; no solved camera calibration. Both files use identical settings.",
        },
        f,
        indent=2,
    )
