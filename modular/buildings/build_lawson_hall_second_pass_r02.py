# Frozen copy of build_lawson_hall_second_pass.py for revision r02 (imports point at the *_r02 part files).
# Lawson Computer Science Building (LWSN): second-pass exterior builder (Rossen batch, exterior-only mode).
# Deterministic. Starts from the first-pass asset (SHA 7a190341...), removes the first-pass exterior shell,
# keeps every interior object (whole-group z shifts so no slab crosses a photographed window row, logged),
# rebuilds the exterior from research/second_pass/buildings/lawson_hall/facade_schedule.md and saves compressed.
# Run:  python audit/second_pass_rossen_next30/tools/run_blender.py --building lawson_hall -- --python <abs path of this file>
import bpy, sys, os, json, hashlib, math, importlib

WC = r"C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\PurdueBlender-next30"
SP = os.path.join(WC, "modular", "buildings", "second_pass")
if SP not in sys.path:
    sys.path.insert(0, SP)
REV = os.environ.get("LWSN_REV", "r02")
LIB = os.environ.get("LWSN_LIB", "build_lawson_hall_lib_r02")
BASE = r"C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\cache\lawson_hall\assets\base_7a190341cef8.blend"
BASE_SHA = "7a190341cef8c612672c6460850abddfd0f4b1b45165ef9dcbd4e41b1e5cc0eb"
OUT = os.environ.get("LWSN_OUT", os.path.join(WC, "modular", "buildings", "lawson_hall.blend"))
REPORT = os.environ.get("LWSN_REPORT", os.path.join(WC, "audit", "lawson_hall", "second_pass", REV, "build_report.json"))

L = importlib.import_module(LIB)
import build_lawson_hall_p1_walls_r02 as P1
import build_lawson_hall_p2_se_r02 as P2
import build_lawson_hall_p3_misc_r02 as P3
for m in (L, P1, P2, P3):
    importlib.reload(m)
for m in (P1, P2, P3):
    m.L = L

REP = {"revision": REV, "base_sha256": BASE_SHA, "deleted": [], "shifts": [], "audit": [], "lights": [], "notes": []}

def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()

# ------------------------------------------------------------------ open base
assert sha256(BASE) == BASE_SHA, "base asset SHA mismatch"
bpy.ops.wm.open_mainfile(filepath=BASE)
scene = bpy.data.scenes["Building_lawson_hall"]
if bpy.context.window is not None:
    bpy.context.window.scene = scene
coll = bpy.data.collections["Asset_lawson_hall"]
root = bpy.data.objects["AssetRoot_lawson_hall"]
REP["render_filepath_before"] = scene.render.filepath
scene.render.filepath = "//"

# ------------------------------------------------------------------ delete the first-pass exterior
DEL_EXACT = {"LWSN_Entrance_Canopies", "LWSN_Entrance_Plazas", "LWSN_Exterior_Brick", "LWSN_First_Floor_Surface",
             "LWSN_Foundation_Base", "LWSN_Limestone_Bands", "LWSN_Mechanical_Penthouse",
             "LWSN_R8_Roof_Surface_With_L3_Terrace_Notch", "LWSN_Rooftop_Mechanical_Units", "LWSN_Site_Lawn",
             "LWSN_Window_Frames", "LWSN_Window_Glazing"}
DEL_PREFIX = ("LWSN_R7_", "LWSN_Rotunda_")
for o in list(coll.all_objects):
    base = o.name.split(".")[0]
    if base in DEL_EXACT or base.startswith(DEL_PREFIX):
        REP["deleted"].append(o.name)
        bpy.data.objects.remove(o, do_unlink=True)
bpy.data.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True)

# ------------------------------------------------------------------ interior: whole-group z shifts (exterior-defect fix)
def wbb(o):
    from mathutils import Vector
    cs = [o.matrix_world @ Vector(c) for c in o.bound_box]
    return (min(c.x for c in cs), max(c.x for c in cs), min(c.y for c in cs), max(c.y for c in cs),
            min(c.z for c in cs), max(c.z for c in cs))

def shift_for(o):
    n = o.name
    if o.type == "LIGHT":
        return 0.9
    if n.startswith(("LWSN_R5_Kurz", "LWSN_R5_Echo")):
        return 0.9
    if n.startswith("LWSN_R3_"):
        return 0.1
    if n.startswith("LWSN_R8_"):
        return 1.1 if wbb(o)[4] < 6.8 else 2.8
    return 0.5

interior = [o for o in coll.all_objects if o is not root]
bpy.context.view_layer.update()
groups = {}
for o in interior:
    if o.parent not in (None, root):
        continue                      # moves with its parent
    dz = shift_for(o)
    o.location.z += dz
    groups.setdefault(dz, 0)
    groups[dz] += 1
    if o.type == "LIGHT":
        d = o.data
        REP["lights"].append({"name": o.name, "type": d.type, "energy": getattr(d, "energy", None),
                              "location": [round(v, 3) for v in o.location]})
REP["shifts"] = {str(k): v for k, v in sorted(groups.items())}
for o in interior:
    if o.parent is None:
        o.parent = root
bpy.context.view_layer.update()

# ------------------------------------------------------------------ materials
mats = P1.make_mats()
P2.add_mats(mats)

# ------------------------------------------------------------------ exterior geometry
L.ACC.clear(); del L.OPEN[:]
ctx = P1.build(REP)
P2.build(ctx, REP)
P3.build(ctx, REP)
made = L.flush(coll, root, mats)
made += P2.letters(coll, root, mats, REP)
REP["new_objects"] = sorted(o.name for o in made)

# ------------------------------------------------------------------ protrusion / opening audit of kept interior objects
P3.interior_audit(ctx, interior, REP)

# below-grade check, measured exactly as sp_render measures (evaluated depsgraph; MESH, CURVE and FONT; hidden
# objects included): sp_render puts its ground plane at the collection's lowest point, so anything below grade
# makes the site apron read as a raised slab. Kept interior objects are raised (logged, brief 1.6); builder
# objects are only reported (a builder bug to fix at its source).
from mathutils import Vector
def ezmin(o, dg):
    oe = o.evaluated_get(dg)
    return min((oe.matrix_world @ Vector(c)).z for c in oe.bound_box)

def depth(o):
    d = 0
    while o.parent is not None:
        o = o.parent; d += 1
    return d

bpy.context.view_layer.update()
REP["raised_below_grade"] = []
for o in sorted((o for o in interior if o.type in ("MESH", "CURVE", "FONT")), key=lambda o: (depth(o), o.name)):
    zmin = ezmin(o, bpy.context.evaluated_depsgraph_get())
    if zmin < -1e-4:
        mw = o.matrix_world.copy(); mw.translation.z -= zmin; o.matrix_world = mw
        bpy.context.view_layer.update()
        REP["raised_below_grade"].append({"name": o.name, "type": o.type, "parent": o.parent.name if o.parent else None,
                                          "hidden": bool(o.hide_render), "zmin_before": round(zmin, 3)})

# ------------------------------------------------------------------ save
bpy.context.view_layer.update()
for o in coll.all_objects:
    if o.parent is None and o is not root:
        o.parent = root
assert tuple(root.matrix_world.translation) == (0.0, 0.0, 0.0)
REP["object_count"] = len(coll.all_objects)
dg = bpy.context.evaluated_depsgraph_get()
low = sorted((ezmin(o, dg), o.name, o.type, bool(o.hide_render)) for o in coll.all_objects if o.type in ("MESH", "CURVE", "FONT"))
REP["lowest_objects"] = [[n, round(z, 3), t, h] for z, n, t, h in low[:12]]
REP["below_grade_after"] = [n for z, n, t, h in low if z < -1e-4]
if REP["below_grade_after"]:
    print("LWSN_WARNING below grade after the raise:", REP["below_grade_after"])
os.makedirs(os.path.dirname(REPORT), exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
REP["out"] = OUT
REP["out_sha256"] = sha256(OUT)
REP["out_bytes"] = os.path.getsize(OUT)
with open(REPORT, "w") as f:
    json.dump(REP, f, indent=1)
print("LWSN_BUILD_OK", REV, REP["out_sha256"][:12], REP["object_count"])
