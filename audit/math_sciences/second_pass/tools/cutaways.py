# Interior-status cutaways for math_sciences (exterior-only mode, brief 1.6 / 11): one cutaway per main axis (+ an
# F03 plan), cheap settings. Opens the blend itself, deletes the faces in front of each section plane IN MEMORY and
# NEVER saves (the file is re-opened for every cut).
# Usage (via run_blender.py): -- <blend> --python cutaways.py -- <blend> <ABS out dir> [res] [samples]
import bpy, bmesh, sys, os, json, importlib.util, math
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
blend, out = os.path.abspath(argv[0]), argv[1]
res = int(argv[2]) if len(argv) > 2 else 1400
samples = int(argv[3]) if len(argv) > 3 else 16
here = os.path.dirname(os.path.abspath(__file__))
repo = os.path.abspath(os.path.join(here, "..", "..", "..", ".."))
spec = importlib.util.spec_from_file_location("sp_render", os.path.join(repo, "scripts", "second_pass", "sp_render.py"))
spr = importlib.util.module_from_spec(spec)
spec.loader.exec_module(spr)
COLL = "Asset_math_sciences"
GROUPS = {"lecture_hall_175": "MATH_175_", "third_floor_library": "MATH_Lib_", "tenth_floor": "MATH_10th_",
          "typical_floors": "MATH_2026_Typical_Floor_", "glazing_support": "MATH_SP_GlazingSupport"}


def group_bounds():
    dg = bpy.context.evaluated_depsgraph_get()
    res_ = {}
    for key, pre in GROUPS.items():
        mn, mx, n = [1e9] * 3, [-1e9] * 3, 0
        for o in bpy.data.collections[COLL].all_objects:
            if o.type != "MESH" or not o.name.startswith(pre):
                continue
            n += 1
            oe = o.evaluated_get(dg)
            for c in oe.bound_box:
                w = oe.matrix_world @ Vector(c)
                for i in range(3):
                    mn[i], mx[i] = min(mn[i], w[i]), max(mx[i], w[i])
        res_[key] = {"objects": n, "min": [round(v, 2) for v in mn], "max": [round(v, 2) for v in mx]} if n else {"objects": 0}
    return res_


def cut_front(axis, value, front_less):
    """Delete (in memory) every face lying entirely on the camera side of the plane axis=value."""
    killed = 0
    for o in bpy.data.collections[COLL].all_objects:
        if o.type != "MESH" or o.hide_render:
            continue
        mw = o.matrix_world.copy()
        if o.data.users > 1:
            o.data = o.data.copy()
        bm = bmesh.new()
        bm.from_mesh(o.data)
        kill = []
        for f in bm.faces:
            ws = [(mw @ v.co)[axis] for v in f.verts]
            if (front_less and max(ws) < value) or ((not front_less) and min(ws) > value):
                kill.append(f)
        if kill:
            bmesh.ops.delete(bm, geom=kill, context="FACES")
            bm.to_mesh(o.data)
            o.data.update()
            killed += len(kill)
        bm.free()
    return killed


os.makedirs(out, exist_ok=True)
meta = {"blend": blend, "sha256": spr.sha256(blend), "res": res, "samples": samples, "cuts": {},
        "method": "faces entirely in front of the section plane deleted in memory + camera clip at the plane; never saved"}
bpy.ops.wm.open_mainfile(filepath=blend)
gb = group_bounds()
meta["group_bounds"] = gb
xc = gb["lecture_hall_175"]["min"][0] / 2 + gb["lecture_hall_175"]["max"][0] / 2 if gb["lecture_hall_175"]["objects"] else 6.0
yc = gb["third_floor_library"]["min"][1] / 2 + gb["third_floor_library"]["max"][1] / 2 if gb["third_floor_library"]["objects"] else -8.0
xc, yc = min(max(xc, -2.0), 14.0), min(max(yc, -26.0), 12.0)
D = 100.0
CUTS = [  # name, axis, plane value, front_less, camera loc, ortho scale, z-rotation override for plans
    ("cut_x_section_looking_east", 0, xc, True, (xc - D, 0.0, 21.5), 74.0),
    ("cut_y_section_looking_north", 1, yc, True, (0.0, yc - D, 21.5), 72.0),
    ("cut_z_plan_ground_floor_z1.6", 2, 1.6, False, (0.0, 0.0, 1.6 + D), 74.0),
    ("cut_z_plan_F03_library_z9.6", 2, 9.6, False, (0.0, 0.0, 9.6 + D), 74.0),
]
for i, (nm, ax, val, fl, loc, scale) in enumerate(CUTS):
    if i:
        bpy.ops.wm.open_mainfile(filepath=blend)
    sc = bpy.context.scene
    mn, mx = spr.world_bounds(list(bpy.data.collections[COLL].all_objects))
    spr.setup_scene(res)
    sc.cycles.samples = samples
    sc.render.image_settings.file_format = "JPEG"
    sc.render.image_settings.quality = 88
    spr.add_ground(mn, mx)
    killed = cut_front(ax, val, fl)
    fd = bpy.data.lights.new("SP_Fill", "SUN")
    fd.energy = 0.0 if ax == 2 else 2.0  # plans are sunlit from above; sections get a near-horizontal fill
    fill = bpy.data.objects.new("SP_Fill", fd)
    sc.collection.objects.link(fill)
    tgt = list(loc)
    tgt[ax] = val
    if ax == 2:
        cd = bpy.data.cameras.new("SP_Cam")
        cd.type, cd.ortho_scale, cd.clip_end = "ORTHO", scale, 5000
        cam = bpy.data.objects.new("SP_Cam", cd)
        sc.collection.objects.link(cam)
        cam.location = loc
        cam.rotation_euler = (0.0, 0.0, math.radians(90))  # image right = world +y (long axis)
        sc.camera = cam
        fill.rotation_euler = (math.radians(20), 0.0, math.radians(-30))
    else:
        cam = spr.cam_at(sc, loc, tgt, ortho=scale)
        d = Vector(tgt) - Vector(loc)
        fill.rotation_euler = (d + Vector((0, 0, -0.12 * d.length))).to_track_quat("-Z", "Y").to_euler()
    cam.data.clip_start = D - 0.02
    sc.render.filepath = os.path.join(out, nm + ".jpg")
    bpy.ops.render.render(write_still=True)
    meta["cuts"][nm] = {"axis": "xyz"[ax], "plane": round(val, 3), "camera": list(loc), "ortho_scale": scale,
                        "faces_removed_in_memory": killed}
    print("CUTAWAY_RENDERED", nm, killed)
json.dump(meta, open(os.path.join(out, "cutaways_meta.json"), "w"), indent=1)
print("CUTAWAYS_DONE")
