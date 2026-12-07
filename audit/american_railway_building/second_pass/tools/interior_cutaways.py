# Interior-status cutaways for american_railway_building (exterior-only mode, brief 1.6).
# Run on a (read-only) asset; never saves. Orthographic section views with camera clipping and fill lights:
#   python audit/second_pass_rossen_next30/tools/run_blender.py --building american_railway_building -- <asset.blend> \
#       --python audit/american_railway_building/second_pass/tools/interior_cutaways.py -- <outdir> [--samples 16] [--res 1100]
import bpy, sys, os, math, json
from mathutils import Vector, Euler

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = argv[0]
opt = lambda k, d: type(d)(argv[argv.index(k) + 1]) if k in argv else d
SAMPLES, RES = opt("--samples", 16), opt("--res", 1100)
os.makedirs(OUT, exist_ok=True)

scene = bpy.data.scenes["Building_american_railway_building"]
try:
    bpy.context.window.scene = scene
except Exception:
    pass
coll = bpy.data.collections["Asset_american_railway_building"]
O = Vector((-0.478138, -0.657878, 0.0))
ROT = math.radians(39.37)
L, W, T = 15.855, 8.282, 0.40
EX = Vector((math.cos(ROT), math.sin(ROT), 0.0))
EY = Vector((-math.sin(ROT), math.cos(ROT), 0.0))


def P(x, y, z):
    return O + EX * x + EY * y + Vector((0.0, 0.0, z))


# inventory of what the interior holds (object names grouped by prefix)
inv = {"exterior_RAILX": 0, "interior_objects": 0, "interior_by_prefix": {}}
for o in coll.all_objects:
    if o.name.startswith("RAILX_") or o.name == "AssetRoot":
        inv["exterior_RAILX"] += 1
        continue
    inv["interior_objects"] += 1
    key = "_".join(o.name.split("_")[:2]) if "_" in o.name else o.name
    inv["interior_by_prefix"][key] = inv["interior_by_prefix"].get(key, 0) + 1
inv["interior_by_prefix"] = dict(sorted(inv["interior_by_prefix"].items()))

r = scene.render
r.engine = "CYCLES"
scene.cycles.device = "CPU"
scene.cycles.samples = SAMPLES
try:
    scene.cycles.use_denoising = True
except Exception:
    pass
r.film_transparent = False
r.image_settings.file_format = "PNG"
if scene.world is None:
    scene.world = bpy.data.worlds.new("cutaway_world")
scene.world.color = (0.6, 0.62, 0.66)


def light(name, loc, rot, sx, sy, power):
    ld = bpy.data.lights.new(name, "AREA")
    ld.shape = "RECTANGLE"
    ld.size, ld.size_y, ld.energy = sx, sy, power
    ob = bpy.data.objects.new(name, ld)
    scene.collection.objects.link(ob)
    ob.location, ob.rotation_euler = loc, rot
    try:
        ob.visible_camera = False
    except Exception:
        pass
    return ob


def look_euler(direction, up_roll=0.0):
    q = direction.to_track_quat("-Z", "Y")
    e = q.to_euler()
    return e


views = []
# longitudinal section: camera outside the SE face looking NW, near wall clipped just inside its inner face
views.append(("cutaway_longitudinal_from_SE", P(0, -30, 4.6), EY, L + 2.4, (30 - (W / 2 - T) + 0.05), (RES, int(RES * 0.62)),
              [(P(0, -(W / 2 - T) + 0.3, 4.6), EY, L - 1.0, 9.0, 2500)]))
# transverse section: camera outside the SW face looking NE
views.append(("cutaway_transverse_from_SW", P(-30, 0, 4.6), EX, W + 3.0, (30 - (L / 2 - T) + 0.05), (int(RES * 0.8), int(RES * 0.8)),
              [(P(-(L / 2 - T) + 0.3, 0, 4.6), EX, W - 1.0, 9.0, 1600)]))
# plan cuts: camera above, everything above the cut height clipped
for nm, zc in (("plan_cut_ground_z2.4", 2.4), ("plan_cut_upper_z6.0", 6.0)):
    views.append((nm, P(0, 0, 40.0), Vector((0, 0, -1)), L + 2.4, 40.0 - zc, (RES, int(RES * 0.62)),
                  [(P(0, 0, zc - 0.15), Vector((0, 0, -1)), L - 1.0, W - 1.0, 2200)]))

done = []
for nm, loc, d, oscale, clip, (rx, ry), lights in views:
    cd = bpy.data.cameras.new(nm)
    cd.type = "ORTHO"
    cd.ortho_scale = oscale
    cd.clip_start, cd.clip_end = clip, 200.0
    cam = bpy.data.objects.new(nm, cd)
    scene.collection.objects.link(cam)
    cam.location = loc
    if d.z < -0.9:   # top view, long axis horizontal
        cam.rotation_euler = Euler((0.0, 0.0, ROT))
    else:
        cam.rotation_euler = look_euler(d)
    made = [light(nm + "_fill%d" % i, lo, look_euler(ld_), sx, sy, pw) for i, (lo, ld_, sx, sy, pw) in enumerate(lights)]
    scene.camera = cam
    r.resolution_x, r.resolution_y, r.resolution_percentage = rx, ry, 100
    r.filepath = os.path.join(OUT, nm + ".png")
    bpy.ops.render.render(write_still=True)
    done.append(r.filepath)
    for ob in made:
        bpy.data.objects.remove(ob, do_unlink=True)
    print("CUTAWAY", nm, flush=True)

inv["renders"] = [os.path.basename(p) for p in done]
inv["settings"] = {"engine": "CYCLES CPU", "samples": SAMPLES, "camera": "orthographic, clip_start section cut", "fill": "area lights inside the cut"}
with open(os.path.join(OUT, "interior_inventory.json"), "w", encoding="utf-8") as f:
    json.dump(inv, f, indent=1)
print("CUTAWAYS_DONE", len(done))
