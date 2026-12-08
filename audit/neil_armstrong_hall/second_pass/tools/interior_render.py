"""Interior review renders for neil_armstrong_hall (Cycles CPU, headless; never saves the asset).

python audit/second_pass_rossen_next30/tools/run_blender.py --building neil_armstrong_hall -- <asset.blend>
       --python audit/neil_armstrong_hall/second_pass/tools/interior_render.py -- <ABS_outdir> <cams.json>
       [--only a,b] [--res 1400] [--samples 48]

cams.json is a list of camera dicts:
  name, loc, look                     camera position and target (asset metres)
  lens | ortho                        perspective focal length (mm) or orthographic scale (m)
  clip_start, clip_end                plan cutaways: ortho camera above the roof, clip_start = cam z - cut z
  shift: [sx, sy]                     lens shift (keeps verticals straight in level interior shots)
  exposure, sky, sun: [elev, az], sun_energy
  hide_prefix: [...]                  hide objects by name prefix for this shot only
  hide_above: z                       hide meshes lying wholly above z for this shot only
  plan_light: {z, rect: [x0, y0, x1, y1], irr}   downward area light just under a plan cut (irr in W/m2)
  fills: [{loc, look, size: [sx, sy], power}]     extra area lights for section views (never seen by the camera)
  res: [w, h]
Everything added here is temporary; the asset file is never written. Output: <outdir>/<name>.png and
<outdir>/interior_render_settings.json (asset sha256, engine settings, every camera as used).
"""
import bpy, sys, os, json, math, hashlib
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:]
OUT, CAMS = argv[0], argv[1]
opt = {"--only": "", "--res": "1400", "--samples": "48"}
for i, a in enumerate(argv):
    if a in opt and i + 1 < len(argv):
        opt[a] = argv[i + 1]
ONLY = [s for s in opt["--only"].split(",") if s]
RES, SAMPLES = int(opt["--res"]), int(opt["--samples"])
if not os.path.isabs(OUT):
    raise SystemExit("interior_render: the output dir must be absolute")
os.makedirs(OUT, exist_ok=True)
cams = json.load(open(CAMS, encoding="utf-8"))
sc = bpy.context.scene
asset = bpy.data.filepath
sha = hashlib.sha256(open(asset, "rb").read()).hexdigest()
objs = list(sc.objects)
orig_hide = {o.name: o.hide_render for o in objs}

# ---------------------------------------------------------------- engine
sc.render.engine = "CYCLES"
sc.cycles.device = "CPU"
sc.cycles.samples = SAMPLES
sc.cycles.use_denoising = True
try:
    sc.cycles.denoiser = "OPENIMAGEDENOISE"
except Exception:
    pass
sc.cycles.max_bounces = 6
sc.cycles.diffuse_bounces = 3
sc.cycles.glossy_bounces = 3
sc.cycles.transmission_bounces = 6
sc.cycles.transparent_max_bounces = 8
sc.render.film_transparent = False
sc.render.resolution_percentage = 100
VT = "Standard"
for vt in ("AgX", "Filmic", "Standard"):
    try:
        sc.view_settings.view_transform = vt
        VT = vt
        break
    except TypeError:
        continue
try:
    sc.view_settings.look = "None"
except TypeError:
    pass

# ---------------------------------------------------------------- world, sun, ground (temporary)
w = bpy.data.worlds.new("IR_World")
w.use_nodes = True
nt = w.node_tree
for n in list(nt.nodes):
    nt.nodes.remove(n)
bg = nt.nodes.new("ShaderNodeBackground")
bg.inputs[0].default_value = (0.62, 0.72, 0.85, 1)
bg.inputs[1].default_value = 0.6
wo = nt.nodes.new("ShaderNodeOutputWorld")
nt.links.new(bg.outputs[0], wo.inputs[0])
sc.world = w

sun_d = bpy.data.lights.new("IR_Sun", "SUN")
sun_d.energy = 2.6
sun_d.angle = math.radians(2)
sun = bpy.data.objects.new("IR_Sun", sun_d)
sc.collection.objects.link(sun)

col = next((c for c in bpy.data.collections if c.name.startswith("Asset_")), None)
mesh_objs = [o for o in (col.all_objects if col else objs) if o.type == "MESH"]
zmin = min((o.matrix_world @ Vector(c)).z for o in mesh_objs for c in o.bound_box)
bpy.ops.mesh.primitive_plane_add(size=900, location=(0, -10, zmin - 0.02))
ground = bpy.context.active_object
ground.name = "IR_Ground"
gm = bpy.data.materials.new("IR_GroundMat")
gm.use_nodes = True
gm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.32, 0.33, 0.3, 1)
ground.data.materials.append(gm)


def minz(o):
    return min((o.matrix_world @ Vector(c)).z for c in o.bound_box)


def area(name, loc, size, power, look=None):
    d = bpy.data.lights.new(name, "AREA")
    d.shape = "RECTANGLE"
    d.size, d.size_y = size
    d.energy = power
    o = bpy.data.objects.new(name, d)
    sc.collection.objects.link(o)
    o.location = loc
    if look is not None:
        o.rotation_euler = (Vector(look) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    o.visible_camera = False
    o.visible_glossy = False
    return o


SP = os.path.join(OUT, "interior_render_settings.json")
KEEP = []
if ONLY and os.path.exists(SP):
    _old = json.load(open(SP, encoding="utf-8"))
    if _old.get("asset_sha256") == sha:
        KEEP = [c for c in _old.get("cameras", []) if c["name"] not in ONLY]
    else:
        print("IR_WARN the old settings record is for another asset sha; its cameras are dropped", flush=True)


def write_settings(log, complete):
    """Rewritten after every camera, so a killed job still leaves a valid record of what it rendered."""
    settings = {"asset": asset, "asset_sha256": sha, "engine": "CYCLES CPU", "samples": SAMPLES,
                "denoiser": "OpenImageDenoise", "bounces": {"max": 6, "diffuse": 3, "glossy": 3, "transmission": 6},
                "view_transform": VT,
                "world": "uniform sky (0.62, 0.72, 0.85) x 0.6 unless a camera sets 'sky'; sun 2.6 at elev 40 az 35 unless set",
                "ground_z": zmin - 0.02, "run_complete": complete, "cameras": KEEP + log}
    tmp = SP + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(settings, f, indent=1)
    os.replace(tmp, SP)


log = []
for cam in cams:
    if ONLY and cam["name"] not in ONLY:
        continue
    tmp = []
    pref = tuple(cam.get("hide_prefix", []))
    ha = cam.get("hide_above")
    nh = 0
    for o in objs:
        if orig_hide[o.name]:
            continue
        if (pref and o.name.startswith(pref)) or (ha is not None and o.type == "MESH" and minz(o) >= ha):
            o.hide_render = True
            nh += 1
    if "plan_light" in cam:
        pl = cam["plan_light"]
        x0, y0, x1, y1 = pl["rect"]
        tmp.append(area("IR_Plan", ((x0 + x1) / 2, (y0 + y1) / 2, pl["z"]), (x1 - x0, y1 - y0),
                        pl.get("irr", 2.5) * (x1 - x0) * (y1 - y0)))
    for f in cam.get("fills", []):
        tmp.append(area("IR_Fill", f["loc"], f["size"], f["power"], f["look"]))
    el, az = cam.get("sun", [40, 35])
    sun.rotation_euler = (math.radians(90 - el), 0, math.radians(az))
    sun_d.energy = cam.get("sun_energy", 2.6)
    bg.inputs[1].default_value = cam.get("sky", 0.6)
    cd = bpy.data.cameras.new("IR_Cam")
    if "ortho" in cam:
        cd.type = "ORTHO"
        cd.ortho_scale = cam["ortho"]
    else:
        cd.lens = cam.get("lens", 24)
    cd.clip_start = cam.get("clip_start", 0.05)
    cd.clip_end = cam.get("clip_end", 2000)
    cd.shift_x, cd.shift_y = cam.get("shift", [0, 0])
    co = bpy.data.objects.new("IR_Cam", cd)
    sc.collection.objects.link(co)
    co.location = cam["loc"]
    co.rotation_euler = (Vector(cam["look"]) - Vector(cam["loc"])).to_track_quat("-Z", "Y").to_euler()
    sc.camera = co
    rx, ry = cam.get("res", [RES, int(RES * 0.62)])
    sc.render.resolution_x, sc.render.resolution_y = rx, ry
    sc.view_settings.exposure = cam.get("exposure", 0.0)
    sc.render.filepath = os.path.join(OUT, cam["name"] + ".png")
    bpy.ops.render.render(write_still=True)
    print("IR_RENDERED", cam["name"], "hidden", nh, flush=True)
    rec = dict(cam)
    rec.update({"file": cam["name"] + ".png", "res": [rx, ry], "hidden_objects": nh})
    log.append(rec)
    write_settings(log, False)
    for o in tmp:
        bpy.data.objects.remove(o, do_unlink=True)
    bpy.data.objects.remove(co, do_unlink=True)
    for o in objs:
        o.hide_render = orig_hide[o.name]

write_settings(log, True)
print("IR_DONE", len(log), sha, flush=True)
