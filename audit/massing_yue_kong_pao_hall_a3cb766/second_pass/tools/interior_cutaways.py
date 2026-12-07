# Interior-status cutaways for massing_yue_kong_pao_hall_a3cb766 (exterior-only mode, brief 1.6).
# Read-only on the asset; never saves. Orthographic section views (camera clip_start cut) with fill lights.
#   python audit/second_pass_rossen_next30/tools/run_blender.py --building massing_yue_kong_pao_hall_a3cb766 -- <ABS asset.blend> \
#       --python <ABS>/audit/massing_yue_kong_pao_hall_a3cb766/second_pass/tools/interior_cutaways.py -- <ABS outdir> [--samples 12] [--res 1100]
# Campus-coordinate asset: building spans about x 14..109, y -570..-508, z 0..~25.
import bpy, sys, os, re, json
from mathutils import Vector, Euler

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = os.path.abspath(argv[0])
opt = lambda k, d: type(d)(argv[argv.index(k) + 1]) if k in argv else d
SAMPLES, RES = opt("--samples", 12), opt("--res", 1100)
os.makedirs(OUT, exist_ok=True)

BID = "massing_yue_kong_pao_hall_a3cb766"
scene = bpy.data.scenes["Building_" + BID]
try:
    bpy.context.window.scene = scene
except Exception:
    pass
coll = bpy.data.collections["Asset_" + BID]

# inventory: object names grouped with trailing digits stripped
inv = {"objects": 0, "by_name": {}}
for o in coll.all_objects:
    inv["objects"] += 1
    key = re.sub(r"[\s_.]*\d+$", "", o.name)
    inv["by_name"][key] = inv["by_name"].get(key, 0) + 1
inv["by_name"] = dict(sorted(inv["by_name"].items()))

r = scene.render
r.engine = "CYCLES"
scene.cycles.device = "CPU"
scene.cycles.samples = SAMPLES
scene.cycles.use_denoising = True
r.film_transparent = False
r.image_settings.file_format = "PNG"
if scene.world is None:
    scene.world = bpy.data.worlds.new("cutaway_world")
scene.world.use_nodes = False
scene.world.color = (0.6, 0.62, 0.66)


def look_euler(direction):
    return direction.to_track_quat("-Z", "Y").to_euler()


def light(name, loc, direction, sx, sy, power):
    ld = bpy.data.lights.new(name, "AREA")
    ld.shape = "RECTANGLE"
    ld.size, ld.size_y, ld.energy = sx, sy, power
    ob = bpy.data.objects.new(name, ld)
    scene.collection.objects.link(ob)
    ob.location, ob.rotation_euler = loc, look_euler(direction)
    ob.visible_camera = False
    return ob


CX, CY = 61.5, -539.0
Y_CUT_S = -564.3     # just inside the south (plaza) wall, which bows north to y = -565.4 at mid-length
X_CUT_W = 26.0       # inside the west wall (x = 14..21 in GIS)
views = [
    ("cutaway_longitudinal_from_S", Vector((CX, -640.0, 9.0)), Vector((0, 1, 0)), 104.0, Y_CUT_S + 640.0, (RES, int(RES * 0.45)),
     [(Vector((CX, Y_CUT_S + 0.4, 9.0)), Vector((0, 1, 0)), 92.0, 18.0, 30000)]),
    ("cutaway_transverse_from_W", Vector((-60.0, CY, 9.0)), Vector((1, 0, 0)), 72.0, X_CUT_W + 60.0, (RES, int(RES * 0.55)),
     [(Vector((X_CUT_W + 0.4, CY, 9.0)), Vector((1, 0, 0)), 60.0, 18.0, 20000)]),
]
for nm, zc in (("plan_cut_z2.5", 2.5), ("plan_cut_z8.5", 8.5)):
    views.append((nm, Vector((CX, CY, 80.0)), Vector((0, 0, -1)), 104.0, 80.0 - zc, (RES, int(RES * 0.68)),
                  [(Vector((CX, CY, zc - 0.2)), Vector((0, 0, -1)), 92.0, 58.0, 30000)]))

done = []
for nm, loc, d, oscale, clip, (rx, ry), lights in views:
    cd = bpy.data.cameras.new(nm)
    cd.type = "ORTHO"
    cd.ortho_scale = oscale
    cd.clip_start, cd.clip_end = clip, 400.0
    cam = bpy.data.objects.new(nm, cd)
    scene.collection.objects.link(cam)
    cam.location = loc
    cam.rotation_euler = Euler((0.0, 0.0, 0.0)) if d.z < -0.9 else look_euler(d)
    made = [light(nm + "_fill%d" % i, lo, ld_, sx, sy, pw) for i, (lo, ld_, sx, sy, pw) in enumerate(lights)]
    scene.camera = cam
    r.resolution_x, r.resolution_y, r.resolution_percentage = rx, ry, 100
    r.filepath = os.path.join(OUT, nm + ".png")
    bpy.ops.render.render(write_still=True)
    done.append(r.filepath)
    for ob in made:
        bpy.data.objects.remove(ob, do_unlink=True)
    print("CUTAWAY", nm, flush=True)

inv["renders"] = [os.path.basename(p) for p in done]
inv["settings"] = {"engine": "CYCLES CPU", "samples": SAMPLES, "camera": "orthographic, clip_start section cut",
                   "cuts": {"south_wall_y": Y_CUT_S, "west_wall_x": X_CUT_W, "plans_z": [2.5, 8.5]}, "fill": "area lights inside the cut"}
with open(os.path.join(OUT, "interior_inventory.json"), "w", encoding="utf-8") as f:
    json.dump(inv, f, indent=1)
print("CUTAWAYS_DONE", len(done))
