# Matched-view and close-up renders for american_railway_building (Cycles CPU, never saves the .blend).
# run: python audit/second_pass_rossen_next30/tools/run_blender.py --building american_railway_building -- \
#        <ABS asset.blend> --python audit/american_railway_building/second_pass/tools/render_matched.py -- \
#        <ABS out_dir> [--views a,b,...] [--scale 0.5] [--samples 16] [--s03 <ABS research_s03_fit.json>]
import bpy, sys, os, json, math
from mathutils import Vector, Matrix, Euler

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = os.path.abspath(argv[0])
opts = {"--views": "all", "--scale": "0.5", "--samples": "16", "--s03": ""}
i = 1
while i < len(argv):
    opts[argv[i]] = argv[i + 1]
    i += 2
SCALE, SAMPLES = float(opts["--scale"]), int(opts["--samples"])
os.makedirs(OUT, exist_ok=True)

scene = bpy.context.scene
L, W = 15.85466274666689, 8.282116078126856
ROT = math.radians(39.37181979057327)
ORG = Vector((-0.4781379699707031, -0.6578778028488159, 0.0))
M = Matrix.Translation(ORG) @ Matrix.Rotation(ROT, 4, "Z")
FACES = {"SE": ((-L / 2, -W / 2), (1, 0), (0, -1)), "NW": ((L / 2, W / 2), (-1, 0), (0, 1)),
         "SW": ((-L / 2, W / 2), (0, -1), (-1, 0)), "NE": ((L / 2, -W / 2), (0, 1), (1, 0))}


def Fw(face, u, z, d):
    p0, t, n = FACES[face]
    return M @ Vector((p0[0] + u * t[0] + d * n[0], p0[1] + u * t[1] + d * n[1], z))


def Bw(x, y, z):
    return M @ Vector((x, y, z))


# ------------------------------------------------------------------ render settings and light
scene.render.engine = "CYCLES"
scene.cycles.device = "CPU"
scene.cycles.samples = SAMPLES
scene.cycles.use_denoising = True
try:
    scene.cycles.denoiser = "OPENIMAGEDENOISE"
except Exception:
    pass
scene.cycles.max_bounces = 6
scene.render.film_transparent = False
scene.view_settings.view_transform = "Standard"
scene.view_settings.look = "None"
scene.view_settings.exposure = -0.3
scene.render.image_settings.file_format = "PNG"
world = bpy.data.worlds.new("RM_World")
world.use_nodes = True
bg = world.node_tree.nodes.get("Background")
bg.inputs["Color"].default_value = (0.62, 0.72, 0.85, 1)
bg.inputs["Strength"].default_value = 0.75
scene.world = world
sun_d = bpy.data.lights.new("RM_Sun", "SUN")
sun_d.energy = 2.4
sun_d.angle = math.radians(3.0)
sun = bpy.data.objects.new("RM_Sun", sun_d)
scene.collection.objects.link(sun)
ground_me = bpy.data.meshes.new("RM_Ground")
gs = 80.0
ground_me.from_pydata([(-gs, -gs, -0.005), (gs, -gs, -0.005), (gs, gs, -0.005), (-gs, gs, -0.005)], [], [(0, 1, 2, 3)])
gm = bpy.data.materials.new("RM_Ground")
gm.use_nodes = True
gm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.32, 0.32, 0.31, 1)
gm.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.95
ground_me.materials.append(gm)
ground = bpy.data.objects.new("RM_Ground", ground_me)
scene.collection.objects.link(ground)


def set_sun(az_deg, el_deg, energy=2.4):
    """az: compass bearing the light comes FROM (0 = north, 90 = east)."""
    az, el = math.radians(az_deg), math.radians(el_deg)
    d = Vector((math.sin(az) * math.cos(el), math.cos(az) * math.cos(el), math.sin(el)))  # towards the sun
    sun.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
    sun_d.energy = energy


cam_d = bpy.data.cameras.new("RM_Cam")
cam = bpy.data.objects.new("RM_Cam", cam_d)
scene.collection.objects.link(cam)
scene.camera = cam


def setup(res, lens, sensor=36.0, shift=(0.0, 0.0), clip=0.05):
    scene.render.resolution_x, scene.render.resolution_y = res
    scene.render.resolution_percentage = int(round(100 * SCALE))
    cam_d.sensor_fit = "HORIZONTAL"
    cam_d.sensor_width = sensor
    cam_d.lens = lens
    cam_d.shift_x, cam_d.shift_y = shift
    cam_d.clip_start = clip
    cam_d.clip_end = 500.0


def look(loc, target, roll=0.0):
    cam.location = loc
    q = (target - loc).to_track_quat("-Z", "Y")
    cam.rotation_euler = q.to_euler()
    if roll:
        cam.rotation_euler.rotate_axis("Z", math.radians(roll))


VIEWS = {}


def view(name):
    def deco(fn):
        VIEWS[name] = fn
        return fn
    return deco


@view("s03_emergency")
def _():
    js = json.load(open(opts["--s03"]))["camera"]
    setup(tuple(js["resolution"]), js["lens_mm_36mm_sensor"])
    cam.location = Vector(js["location"])
    cam.rotation_euler = Euler([math.radians(v) for v in js["rotation_euler_deg"]], "XYZ")
    set_sun(230, 35, 1.2)   # overcast-looking: weak sun from the SW, strong sky


@view("spoint02_fit")
def _():
    setup((1600, 789), 43.204, shift=(0.4825, 0.1666))
    cam.location = Vector((30.829, -5.503, 1.152))
    cam.rotation_euler = Euler((math.radians(90), 0, math.radians(103.37)), "XYZ")
    set_sun(200, 55, 2.6)


@view("study2015_fit")
def _():
    setup((744, 852), 43.86, shift=(0.0, 0.239))
    cam.location = Vector((-21.09, -9.25, 1.48))
    cam.rotation_euler = Euler((math.radians(90), 0, math.radians(-69.8)), "XYZ")
    set_sun(230, 45, 2.4)


@view("close_sw_entrance")
def _():
    setup((1500, 1000), 35.0)
    look(Fw("SW", W / 2, 1.6, 6.5), Fw("SW", W / 2, 1.7, 0.0))
    set_sun(230, 40, 2.4)


@view("close_sw_tablet")
def _():
    setup((1500, 1000), 50.0)
    look(Fw("SW", W / 2 + 0.8, 1.7, 9.0), Fw("SW", W / 2, 6.6, 0.0))
    set_sun(230, 40, 2.4)


@view("close_se_arches")
def _():
    setup((1500, 1000), 35.0)
    look(Fw("SE", 5.2, 2.0, 7.5), Fw("SE", 3.6, 5.2, 0.0))
    set_sun(150, 40, 2.4)


@view("close_se_door")
def _():
    setup((1500, 1000), 35.0)
    look(Fw("SE", 7.93, 1.6, 5.5), Fw("SE", 7.93, 1.6, 0.0))
    set_sun(150, 40, 2.4)


@view("close_cornice_corner")
def _():
    setup((1500, 1000), 35.0)
    c = Bw(-L / 2, -W / 2, 7.4)
    look(Bw(-L / 2 - 3.2, -W / 2 - 3.2, 4.6), c)
    set_sun(190, 40, 2.4)


@view("close_glazing_nw")
def _():
    setup((1500, 1000), 35.0)
    look(Fw("NW", 7.6, 3.4, 3.2), Fw("NW", 6.85, 4.6, 0.0))
    set_sun(320, 35, 2.0)


@view("close_glazing_se_ground")
def _():
    setup((1500, 1000), 35.0)
    look(Fw("SE", 3.3, 1.6, 3.0), Fw("SE", 4.17, 1.9, 0.0))
    set_sun(150, 40, 2.4)


@view("close_ne_yard")
def _():
    setup((1500, 1000), 28.0)
    look(Bw(L / 2 + 9.0, -W / 2 - 7.0, 1.7), Bw(L / 2 + 1.0, 0.0, 2.4))
    set_sun(120, 40, 2.4)


@view("close_nw_louver")   # r02: NW frieze louver near corner D (S11)
def _():
    setup((1500, 1000), 50.0)
    look(Fw("NW", 12.6, 3.0, 6.0), Fw("NW", 13.81, 7.0, 0.0))
    set_sun(320, 35, 2.0)


@view("close_se_pad_base")   # r02: SE landing pad, storefront and the soldier water table
def _():
    setup((1500, 1000), 35.0)
    look(Fw("SE", 10.6, 1.5, 5.0), Fw("SE", 7.0, 0.6, 0.0))
    set_sun(150, 40, 2.4)


@view("close_roof")   # r02: roof vents and drain from above the SE side
def _():
    setup((1500, 1000), 35.0)
    look(Bw(-2.0, -W / 2 - 7.0, 15.5), Bw(-1.5, 0.0, 9.3))
    set_sun(200, 50, 2.4)


names = list(VIEWS) if opts["--views"] == "all" else opts["--views"].split(",")
meta = {"engine": "CYCLES", "device": "CPU", "samples": SAMPLES, "scale": SCALE, "views": {}}
for nm in names:
    if nm == "s03_emergency" and not opts["--s03"]:
        continue
    VIEWS[nm]()
    scene.render.filepath = os.path.join(OUT, nm + ".png")
    bpy.ops.render.render(write_still=True)
    meta["views"][nm] = {"location": list(cam.location), "rotation_euler_deg": [math.degrees(a) for a in cam.rotation_euler],
                         "lens_mm": cam_d.lens, "sensor_mm": cam_d.sensor_width, "shift": [cam_d.shift_x, cam_d.shift_y],
                         "resolution": [scene.render.resolution_x, scene.render.resolution_y, scene.render.resolution_percentage]}
    print("RENDERED", nm)
with open(os.path.join(OUT, "matched_render_meta.json"), "w") as f:
    json.dump(meta, f, indent=1)
