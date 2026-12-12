# Lawson Computer Science Building (LWSN): second-pass exterior builder (Rossen batch, exterior-only mode).
# Deterministic. Starts from the first-pass asset (SHA 7a190341...), removes the first-pass exterior shell,
# keeps every interior object (whole-group z shifts so no slab crosses a photographed window row, logged),
# rebuilds the exterior from research/second_pass/buildings/lawson_hall/facade_schedule.md and saves compressed.
# Run:  python audit/second_pass_rossen_next30/tools/run_blender.py --building lawson_hall -- --python <abs path of this file>
import bpy, sys, os, json, hashlib, math, importlib
from pathlib import Path

WC = str(Path(__file__).resolve().parents[2])
SP = os.path.join(WC, "modular", "buildings", "second_pass")
if SP not in sys.path:
    sys.path.insert(0, SP)
REV = os.environ.get("LWSN_REV", "r05")
LIB = os.environ.get("LWSN_LIB", "build_lawson_hall_lib")
BASE = os.environ.get("LWSN_BASE", os.path.join(WC, "base_7a190341cef8.blend"))
BASE_SHA = "7a190341cef8c612672c6460850abddfd0f4b1b45165ef9dcbd4e41b1e5cc0eb"
OUT = os.environ.get("LWSN_OUT", os.path.join(WC, "modular", "buildings", "lawson_hall.blend"))
REPORT = os.environ.get("LWSN_REPORT", os.path.join(WC, "audit", "lawson_hall", "second_pass", REV, "build_report.json"))

L = importlib.import_module(LIB)
import build_lawson_hall_p1_walls as P1
import build_lawson_hall_p2_se as P2
import build_lawson_hall_p3_misc as P3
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

# r03: trim the two kept first-pass floor slabs where they show on the exterior (brief 1.6 exterior-defect fix, logged).
# Probe evidence (r02 asset, tools/lwsn_probe_rays.py): Floor_2 sticks out of the north wall to y 42.268 over the
# north areaway (x -3.0..0.96; the "grey plates" in c_north) and Floor_3 (top 10.0, normals inverted) z-fights with
# the SE terrace paving at 10.0 (the black patch in the roof view). Split along vertical planes, drop the faces
# whose centre lies in the cut region, close the cut with side quads, recompute normals. World space, bmesh only.
import bmesh
from mathutils import Vector

def _pip(p, poly):
    x, y = p; c = False; n = len(poly)
    for i in range(n):
        (x1, y1), (x2, y2) = poly[i], poly[(i + 1) % n]
        if (y1 > y) != (y2 > y) and x < x1 + (y - y1) * (x2 - x1) / (y2 - y1):
            c = not c
    return c

def cut_slab(o, planes, drop, label):
    if o.data.users > 1:
        o.data = o.data.copy()
    me = o.data; mw = o.matrix_world.copy()
    bm = bmesh.new(); bm.from_mesh(me); bm.transform(mw)
    nv0, nf0 = len(bm.verts), len(bm.faces)
    for co, no in planes:
        bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], dist=1e-5,
                               plane_co=Vector(co), plane_no=Vector(no))
    dead = [f for f in bm.faces if drop(f.calc_center_median())]
    bmesh.ops.delete(bm, geom=dead, context="FACES")
    zs = [v.co.z for v in bm.verts]; zt, zb = max(zs), min(zs)
    bnd = [e for e in bm.edges if len(e.link_faces) == 1]
    top = [e for e in bnd if all(abs(v.co.z - zt) < 1e-3 for v in e.verts)]
    bot = [e for e in bnd if all(abs(v.co.z - zb) < 1e-3 for v in e.verts)]
    made = 0
    for e in top:
        a, b = e.verts
        for eb in bot:
            c, d = eb.verts
            m1 = (c.co.xy - a.co.xy).length < 1e-3 and (d.co.xy - b.co.xy).length < 1e-3
            m2 = (d.co.xy - a.co.xy).length < 1e-3 and (c.co.xy - b.co.xy).length < 1e-3
            if m1 or m2:
                a2, b2 = (c, d) if m1 else (d, c)
                bm.faces.new((a, b, b2, a2)); made += 1
                break
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    nm = sum(1 for e in bm.edges if len(e.link_faces) != 2)
    bm.transform(mw.inverted()); bm.to_mesh(me); me.update(); bm.free()
    REP["slab_cuts"].append({"name": o.name, "cut": label, "verts": [nv0, len(me.vertices)], "faces": [nf0, len(me.polygons)],
                             "deleted_faces": len(dead), "side_quads": made, "non_manifold_edges_after": nm,
                             "z": [round(zb, 3), round(zt, 3)]})

REP["slab_cuts"] = []
T2, T3 = P1.T2, P1.T3
TERR = [(T3[0], -50.0), (20.0, -50.0), (20.0, T2[1]), T2, T3]          # terrace quadrant minus the tower triangle
dn = Vector((T2[1] - T3[1], -(T2[0] - T3[0]), 0.0)).normalized()
for nm_ in ("LWSN_R8_Floor_2_GIS_Outline_Slab", "LWSN_R8_Floor_3_GIS_Outline_Slab"):
    cut_slab(bpy.data.objects[nm_], [((0.0, 40.45, 0.0), (0.0, 1.0, 0.0))], lambda c: c.y > 40.45,
             "y > 40.45 (inside the 0.40 north wall; removes the areaway overhang)")
cut_slab(bpy.data.objects["LWSN_R8_Floor_3_GIS_Outline_Slab"],
         [((T3[0], 0.0, 0.0), (1.0, 0.0, 0.0)), ((0.0, T2[1], 0.0), (0.0, 1.0, 0.0)), ((T3[0], T3[1], 0.0), tuple(dn))],
         lambda c: _pip((c.x, c.y), TERR), "SE terrace polygon T4-T3-T2-T1 (open-air terrace over the pavilion)")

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

# r03: Blender keeps an object's world matrix only at runtime; an object excluded from the depsgraph (hide_viewport)
# reopens with an identity matrix, so the 4 audit-hidden furniture pieces measured z -0.345 on a fresh open (probe
# r02). Keep every object viewport-evaluated; render hiding (hide_render) is unchanged. Logged.
REP["viewport_unhidden"] = []
for o in coll.all_objects:
    if o.hide_viewport:
        o.hide_viewport = False
        REP["viewport_unhidden"].append({"name": o.name, "hide_render": bool(o.hide_render)})
# r03: two scene lights outside the asset collection (LWSN_Sun 4.2, LWSN_Sky_Fill 1.2, inherited from the base file)
# stayed on in every sp_render view on top of the standard rig (review_r01 finding 12). They are not asset objects;
# remove them so renders use only the harness lighting. Lights inside Asset_lawson_hall are kept. Logged.
_inside = set(coll.all_objects)
REP["removed_scene_lights"] = []
for o in list(bpy.data.objects):
    if o.type == "LIGHT" and o not in _inside:
        REP["removed_scene_lights"].append({"name": o.name, "type": o.data.type,
                                            "energy": getattr(o.data, "energy", None)})
        bpy.data.objects.remove(o, do_unlink=True)
bpy.context.view_layer.update()
REP["raised_below_grade"] = []
for o in sorted((o for o in interior if o.type in ("MESH", "CURVE", "FONT")), key=lambda o: (depth(o), o.name)):
    zmin = ezmin(o, bpy.context.evaluated_depsgraph_get())
    if zmin < -1e-4:
        mw = o.matrix_world.copy(); mw.translation.z -= zmin; o.matrix_world = mw
        bpy.context.view_layer.update()
        REP["raised_below_grade"].append({"name": o.name, "type": o.type, "parent": o.parent.name if o.parent else None,
                                          "hidden": bool(o.hide_render), "zmin_before": round(zmin, 3)})

# Interior changes follow inherited-object audits and preserve the exterior shell.
import build_lawson_hall_interiors_r04 as I
I.build(coll, root, P1, P3, cut_slab, REP)
import build_lawson_hall_completion_r05 as C
C.build(coll, root, cut_slab, REP)
bpy.data.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True)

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
