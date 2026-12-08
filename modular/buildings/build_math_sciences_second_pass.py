# Math Sciences (math_sciences) - second-pass exterior builder (Rossen next30, exterior-only mode).
# Run: python audit/second_pass_rossen_next30/tools/run_blender.py --building math_sciences -- \
#        modular/buildings/math_sciences.blend --python modular/buildings/build_math_sciences_second_pass.py
# Always rebuilds from the verified r00 baseline (SHA below); interior objects are kept (moved/hidden only
# where they caused exterior defects, all logged in the build report).
import bpy, os, re, sys, json, hashlib
from mathutils import Vector, Matrix

BASE_SHA = "6b9b873d0f82dfc411a450c03e4f21849bbb40c9c3472bb0e7a653f92e4b7c3f"
HERE = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.getcwd()
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
ASSET = os.path.join(REPO, "modular", "buildings", "math_sciences.blend")
CACHE_BASE = os.environ.get("MATH_SCI_BASE_BLEND", r"C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\cache\math_sciences\assets\r00_6b9b873d0f82.blend")
REPORT = os.environ.get("MATH_SCI_REPORT", os.path.join(REPO, "audit", "math_sciences", "second_pass", "build_report.json"))
REV = os.environ.get("MATH_SCI_REV", "r02")
ASSET_OUT = os.environ.get("MATH_SCI_OUT", ASSET)  # preview builds can write to the cache instead of the asset


def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def _exec(name):
    p = os.path.join(HERE, name)
    exec(compile(open(p, encoding="utf-8").read(), p, "exec"), globals())


rep = {"revision": REV, "base_sha256": BASE_SHA, "deleted": [], "moved": {}, "clamped": [], "hidden": [],
       "rebuilt_slabs": [], "reparented": [], "url_props_cleaned": [], "materials_assigned": [], "notes": []}


# Blender 5.x keeps matrix_world at runtime only; objects disabled in viewports are not evaluated on load, so their
# matrix_world is identity (stale). All transform work below uses the saved parent chain instead.
def true_world(o):
    if o.parent is None:
        return o.matrix_basis.copy()
    return true_world(o.parent) @ o.matrix_parent_inverse @ o.matrix_basis


def set_world(o, W):
    if o.parent is None:
        o.matrix_basis = W
    else:
        o.matrix_basis = (true_world(o.parent) @ o.matrix_parent_inverse).inverted() @ W


def anc_in(o, names):
    p = o.parent
    while p is not None:
        if p.name in names:
            return True
        p = p.parent
    return False

cur = bpy.data.filepath
if not cur or not os.path.exists(cur) or sha256(cur) != BASE_SHA:
    if sha256(CACHE_BASE) != BASE_SHA:
        raise RuntimeError("baseline cache copy SHA mismatch: " + CACHE_BASE)
    bpy.ops.wm.open_mainfile(filepath=CACHE_BASE)
    rep["notes"].append("loaded baseline from cache copy " + CACHE_BASE)

_exec("build_math_sciences_sp_lib.py")

scene = bpy.data.scenes["Building_math_sciences"]
VL = scene.view_layers[0]
COLL = bpy.data.collections["Asset_math_sciences"]
ROOT = bpy.data.objects["AssetRoot_math_sciences"]

# ---------------------------------------------------------------- 1. delete superseded exterior objects
DELETE = [r"^MATH_SP_", r"^MATH_Ground_Slab", r"^MATH_Corner_Tower", r"^MATH_End_(Glass|Mullion|Wall)", r"^MATH_Pilotis",
          r"^MATH_Ground_Curtain", r"^MATH_Entrance_Canopy", r"^MATH_Fin_", r"^MATH_Rooftop_Penthouse", r"^MATH_Penthouse_",
          r"^MATH_Communications_Mast", r"^MATH_Antenna", r"^MATH_West_Plaza", r"^MATH_Lantern", r"^MATH_Corrected_GIS_",
          r"^MATH_2026_(Perforated_Brick|Recessed_Facade|Limestone_Window|Aluminum_Mullion|East_Entrance)",
          r"^MATH_10th_Ribbon_Glass_(East|West)"]  # first-pass 10th-floor ribbon glazing, superseded by the new facade
DRX = re.compile("|".join(DELETE))
dels = [o for o in bpy.data.objects if DRX.match(o.name)]
dset = {o.name for o in dels}
dev = []
for o in bpy.data.objects:  # sanity: saved-chain matrix vs evaluated matrix for evaluated (viewport-enabled) objects
    if not o.hide_viewport and o.parent_type == "OBJECT" and not o.constraints:
        d = max(abs(true_world(o)[i][j] - o.matrix_world[i][j]) for i in range(4) for j in range(4))
        if d > 1e-3:
            dev.append(o.name)
rep["true_world_vs_evaluated_mismatch"] = dev[:50]
rep["objects_with_constraints_or_nonobject_parent"] = [o.name for o in bpy.data.objects if o.constraints or (o.parent and o.parent_type != "OBJECT")]
for o in bpy.data.objects:
    if o.name not in dset and o.parent is not None and o.parent.name in dset:
        mw = true_world(o)
        o.parent = ROOT
        o.matrix_parent_inverse = Matrix.Identity(4)
        set_world(o, mw)
        rep["reparented"].append(o.name + " (parent deleted)")
for o in dels:
    rep["deleted"].append(o.name)
    bpy.data.objects.remove(o, do_unlink=True)
VL.update()


# ---------------------------------------------------------------- 2. interior fixes (exterior-visible defects only)
def move_set(key, regex, delta):
    rx = re.compile(regex)
    objs = [o for o in bpy.data.objects if rx.match(o.name)]
    names = {o.name for o in objs}
    T = Matrix.Translation(Vector(delta))
    moved = []
    for o in objs:
        if anc_in(o, names):
            continue
        set_world(o, T @ true_world(o))
        moved.append(o.name)
    VL.update()
    rep["moved"][key] = {"delta_m": list(delta), "regex": regex, "top_level_moved": moved, "set_size": len(objs)}


move_set("third_floor_library_set", r"^(MATH_Lib_|MATH_2026_Library_|MATH_2026_Inferred_Group_Room_|MATH_2026_Testing_Room_352_|MATH_2026_Third_Floor_)", (4.6, -18.0, 1.47))
move_set("tenth_floor_set", r"^MATH_10th_", (6.8, -3.5, 2.57))
# coincident (coplanar overlapping) faces render black in Cycles; these two pairs can be seen through the glazing
# (coplanar_audit.py): nudge one member of each pair by a few millimetres
move_set("coplanar_lib_border_terrazzo", r"^MATH_Lib_Border_Terrazzo$", (0.0, 0.0, -0.003))

for o in bpy.data.objects:
    if o.type == "MESH" and re.match(r"^MATH_10th_(Floor_Walnut_Parquet|Ceiling|Feature_Wall_(North|South))", o.name):
        if o.data.users > 1:
            o.data = o.data.copy()
        mw = true_world(o)
        mi = mw.inverted()
        for v in o.data.vertices:
            w = mw @ v.co
            w.x = min(max(w.x, -2.30), 14.15)
            w.y = min(max(w.y, -28.10), 14.45)
            v.co = mi @ w
        o.data.update()
        rep["clamped"].append(o.name)

PLATE = [(-5.25, -26.75), (-2.30, -26.75), (-2.30, -28.10), (14.15, -28.10), (14.15, -26.75), (17.05, -26.75),
         (17.05, 13.05), (14.15, 13.05), (14.15, 14.45), (-2.30, 14.45), (-2.30, 13.05), (-5.25, 13.05)]
CPLATE = [(-2.30, -28.10), (14.15, -28.10), (14.15, 14.45), (-2.30, 14.45)]
FLV = {"02": 4.602, "03": 8.047, "04": 11.491, "05": 14.935, "06": 18.379, "07": 21.824, "08": 25.268, "09": 28.712, "10": 32.370}
for o in list(bpy.data.objects):
    m = re.match(r"^MATH_2026_Typical_Floor_(\d\d)$", o.name)
    if not m or o.type != "MESH" or m.group(1) not in FLV:
        continue
    poly = CPLATE if m.group(1) == "10" else PLATE
    top = FLV[m.group(1)] - 0.02
    bot = top - 0.16
    n = len(poly)
    verts = [(x, y, bot) for x, y in poly] + [(x, y, top) for x, y in poly]
    faces = [tuple(range(n - 1, -1, -1)), tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
    me = bpy.data.meshes.new(o.name + "_plate")
    me.from_pydata(verts, [], faces)
    for mt in o.data.materials:
        me.materials.append(mt)
    o.data = me
    o.parent = ROOT
    o.matrix_parent_inverse = Matrix.Identity(4)
    set_world(o, Matrix.Identity(4))
    rep["rebuilt_slabs"].append(o.name)

for o in COLL.all_objects:
    if o is not ROOT and o.parent is None:
        mw = true_world(o)
        o.parent = ROOT
        o.matrix_parent_inverse = Matrix.Identity(4)
        set_world(o, mw)
        rep["reparented"].append(o.name)
VL.update()

# r02: the ground floor between y -21.46 and -4.59 is an open breezeway (PURDUE_EVENTS_EAST); the first-pass lecture
# hall 175 set stood in it, so it is hidden (kept in the file, logged) before the hidden-object bake below.
h175 = [o for o in bpy.data.objects if re.match(r"^MATH_175_", o.name)]
for o in h175:
    o.hide_render = True
    o.hide_viewport = True
rep["hidden"].append("lecture hall 175 set (%d objects): stood in the open ground-floor breezeway (PURDUE_EVENTS_EAST)" % len(h175))
# r02: review_r01 saw a bare-lamp hot spot through the W strip at F03 (y 5.8, z 10.7). The first-pass library ceiling
# point lights (700 W, size 0, 0.39 m under the F03 plate ceiling) blow out the ceiling above them, so they are hidden
# (kept in the file, logged); the F03 plate ceiling keeps the same faint emission as every other floor.
hl = [o for o in bpy.data.objects if o.type == "LIGHT" and re.match(r"^MATH_Lib_Ceiling_", o.name)]
for o in hl:
    o.hide_render = True
    o.hide_viewport = True
rep["hidden"].append("F03 library ceiling point lights (%d): bare 700 W lamps 0.39 m under the plate ceiling made a hot "
                     "spot seen through the W strip (review_r01)" % len(hl))

# hidden (viewport-disabled / render-hidden) meshes: bake the saved world transform into single-user mesh data and
# give them an identity world, so any tool that reads matrix_world after a fresh open gets their true position.
LBX = {"x": (-18.80, 18.57), "y": (-34.18, 33.80), "z": (0.0, 42.9)}
rep["hidden_baked"], rep["hidden_clamped"] = [], []
for o in list(COLL.all_objects):
    if o is ROOT or not (o.hide_viewport or o.hide_render):
        continue
    if o.type != "MESH" or o.children:
        rep["notes"].append("hidden object not baked: %s (%s, %d children)" % (o.name, o.type, len(o.children)))
        continue
    W = true_world(o)
    if o.data.users > 1:
        o.data = o.data.copy()
    o.data.transform(W, shape_keys=True)
    if W.determinant() < 0:
        o.data.flip_normals()
    out = False
    for v in o.data.vertices:
        c = v.co.copy()
        v.co.x = min(max(c.x, LBX["x"][0]), LBX["x"][1])
        v.co.y = min(max(c.y, LBX["y"][0]), LBX["y"][1])
        v.co.z = min(max(c.z, LBX["z"][0]), LBX["z"][1])
        out = out or (v.co - c).length > 1e-6
    o.data.update()
    if o.parent is not None:
        o.matrix_parent_inverse = true_world(o.parent).inverted()
    o.matrix_basis = Matrix.Identity(4)
    rep["hidden_baked"].append(o.name)
    if out:
        rep["hidden_clamped"].append(o.name)
VL.update()

ref = bpy.data.collections.get("Reference_Incompatible_Geometry_math_sciences")
if ref is not None:
    ref.hide_render = True
    lc = VL.layer_collection.children.get(ref.name)
    if lc is not None:
        lc.exclude = True
    rep["hidden"].append("collection " + ref.name + " (hide_render + excluded; %d objects)" % len(ref.all_objects))

URLRX = re.compile(r"https?://\S+\.(jpe?g|png|gif|tiff?|webp)", re.I)
NOTE = "image URL removed for portability; cited in reference_index.json"
for coll in (bpy.data.objects, bpy.data.meshes, bpy.data.materials, bpy.data.collections, bpy.data.scenes, bpy.data.curves):
    for idb in coll:
        for k in list(idb.keys()):
            v = idb[k]
            if isinstance(v, str) and URLRX.search(v):
                idb[k] = URLRX.sub(NOTE, v)
                rep["url_props_cleaned"].append("%s[%s]" % (idb.name, k))

# ---------------------------------------------------------------- 3. materials
M = {}
def _m(key, mat):
    M[key] = mat.name

_m("brick", brick_mat(PFX + "Brick_RedBrown", (0.24, 0.105, 0.070), (0.30, 0.135, 0.090), (0.42, 0.40, 0.36)))
# r02: warm buff precast. review_r01 sampled r01 (albedo 0.78/0.77/0.73) at sRGB 170/173/173 in sun against EVENTS
# 187/180/173 (hue ~31 deg, s 0.07); per-channel render gain from that sample -> albedo for hue 31-35 deg (estimate)
_m("white", principled(PFX + "Precast_White", (0.84, 0.75, 0.645), 0.55))
_m("frame", principled(PFX + "Frame_White", (0.80, 0.80, 0.78), 0.35))
_m("glass", glass_mat(PFX + "Glass_Tinted"))
_m("spandrel", principled(PFX + "Glass_Spandrel", (0.016, 0.016, 0.015), 0.08, 0.0, 0.7))
_m("hopper", glass_mat(PFX + "Glass_Hopper", tint=(0.16, 0.17, 0.18)))
_m("silver", principled(PFX + "Aluminum_Clear_Anodized", (0.62, 0.63, 0.64), 0.30, 0.85))
_m("screen_silver", ribbed_mat(PFX + "Metal_Screen_Silver", (0.60, 0.67, 0.76)))  # RA7: light blue-grey
_m("coping_metal", principled(PFX + "Coping_Metal", (0.33, 0.34, 0.35), 0.40, 0.70))
_m("metal_dark", principled(PFX + "Metal_Dark", (0.10, 0.10, 0.11), 0.45, 0.60))
_m("steel", principled(PFX + "Steel_Galvanized", (0.45, 0.46, 0.46), 0.45, 0.80))
_m("downlight", principled(PFX + "Downlight", (0.9, 0.9, 0.88), 0.5, 0.0, 0.5, (1.0, 0.93, 0.80), 2.0))
_m("louvre", principled(PFX + "Louvre_Dark", (0.025, 0.025, 0.028), 0.6))
_m("louvre_slat", principled(PFX + "Louvre_Slat", (0.10, 0.10, 0.10), 0.5, 0.4))
_m("membrane", principled(PFX + "Roof_Membrane", (0.085, 0.085, 0.09), 0.85))
_m("membrane_light", principled(PFX + "Roof_Membrane_Grey", (0.25, 0.25, 0.25), 0.85))
_m("curb", principled(PFX + "Roof_Curb_Light", (0.55, 0.55, 0.53), 0.7))
_m("metal", ribbed_mat(PFX + "Metal_Enclosure_Grey", (0.50, 0.51, 0.52), 0.25))
_m("hvac", principled(PFX + "HVAC_White", (0.70, 0.71, 0.71), 0.45, 0.2))
_m("hvac_dark", principled(PFX + "HVAC_Top_Dark", (0.12, 0.12, 0.13), 0.6, 0.3))
_m("bronze", principled(PFX + "Storefront_Bronze", (0.055, 0.042, 0.032), 0.35, 0.6))
_m("soffit", principled(PFX + "Soffit_White", (0.72, 0.69, 0.64), 0.7))
_m("paving", principled(PFX + "Paving_Concrete", (0.42, 0.41, 0.39), 0.85))
_m("terrazzo", principled(PFX + "Floor_Terrazzo", (0.48, 0.46, 0.43), 0.4))
_m("joint", principled(PFX + "Brick_Joint_Dark", (0.10, 0.07, 0.06), 0.9))
_m("int_wall", principled(PFX + "Int_Wall_Light", (0.60, 0.58, 0.54), 0.8))
_m("int_ceiling", principled(PFX + "Int_Ceiling_Lit", (0.70, 0.70, 0.68), 0.8, 0.0, 0.5, (1.0, 0.95, 0.85), 0.045))
_m("blind", principled(PFX + "Int_Blind", (0.62, 0.62, 0.60), 0.7))

# ---------------------------------------------------------------- 4. exterior + glazing support
# r02 (RESEARCH ANSWER 7 item 1): photo storey pitch 3.556 m from F02 = 4.60 (F02 sill 5.20, F09 head 32.00, F10 =
# side deck 33.05). FL_GIS = the GIS fid227 levels used up to r01; the kept legacy floor plates stay at those levels
# (they sit inside the 1.6 m opaque spandrels: drift FL - FL_GIS <= 0.78 m).
FL_GIS = [4.602, 8.047, 11.491, 14.935, 18.379, 21.824, 25.268, 28.712, 32.370]
FL = [round(4.600 + 3.556 * i, 3) for i in range(8)]
# F10 (central block only): RESEARCH ANSWER 8 (a) measured the F10 head at 35.82 on FLICKR_4062109632 (central N face,
# 1:1, anchored to the LIDAR2018 coping 37.40) -> level 35.82 - 2.51 = 33.31. The GIS levels also give a taller top
# storey (3.658 vs 3.444 m); scaled by 3.556/3.444 that is 3.777 m -> 33.27.
FL.append(33.31)
for _f in ("tower", "roof", "ground", "wings"):
    _exec("build_math_sciences_sp_%s.py" % _f)
new_objs = build_tower() + build_roof() + build_ground() + build_wings() + build_support()
rep["new_objects"] = sorted(o.name for o in new_objs)

for o in COLL.all_objects:
    if o.type in ("MESH", "FONT", "CURVE") and o.data is not None and len(o.data.materials) == 0:
        o.data.materials.append(bpy.data.materials[M["int_wall"]])
        rep["materials_assigned"].append(o.name)

# ---------------------------------------------------------------- 5. checks, purge, save
VL.update()
mn, mx = [1e9] * 3, [-1e9] * 3
amn, amx = [1e9] * 3, [-1e9] * 3
for o in COLL.all_objects:
    if o.type != "MESH":
        continue
    W = true_world(o)
    pts = [W @ v.co for v in o.data.vertices] if (o.hide_viewport or o.hide_render) else [W @ Vector(c) for c in o.bound_box]
    for w in pts:
        for i in range(3):
            amn[i], amx[i] = min(amn[i], w[i]), max(amx[i], w[i])
            if not o.hide_render:
                mn[i], mx[i] = min(mn[i], w[i]), max(mx[i], w[i])
rep["bounds_world"] = {"min": [round(v, 3) for v in mn], "max": [round(v, 3) for v in mx]}
rep["bounds_world_incl_hidden"] = {"min": [round(v, 3) for v in amn], "max": [round(v, 3) for v in amx]}
LB = {"x": [-18.815, 18.58], "y": [-34.19, 33.805], "z": [0.0, 42.9]}
rep["within_manifest_bounds"] = (amn[0] >= LB["x"][0] - 0.01 and amx[0] <= LB["x"][1] + 0.01 and amn[1] >= LB["y"][0] - 0.01
                                 and amx[1] <= LB["y"][1] + 0.01 and amn[2] >= LB["z"][0] - 0.01 and amx[2] <= LB["z"][1] + 0.01)


def anc(o):
    while o.parent is not None:
        o = o.parent
    return o


rep["objects_not_under_root"] = [o.name for o in COLL.all_objects if o is not ROOT and anc(o) is not ROOT]
rep["root_matrix_identity"] = all(abs(ROOT.matrix_world[i][j] - (1.0 if i == j else 0.0)) < 1e-6 for i in range(4) for j in range(4))
bpy.data.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True)
rep["images"] = [i.name for i in bpy.data.images]
rep["libraries"] = [l.filepath for l in bpy.data.libraries]
scene.render.filepath = "//"
try:
    bpy.ops.file.pack_all()
except Exception as ex:
    rep["notes"].append("pack_all: %s" % ex)
rep["object_count_collection"] = len(COLL.all_objects)
rep["object_count_total"] = len(bpy.data.objects)
bpy.ops.wm.save_as_mainfile(filepath=ASSET_OUT, compress=True)
rep["saved"] = ASSET_OUT
rep["sha256"] = sha256(ASSET_OUT)
rep["bytes"] = os.path.getsize(ASSET_OUT)
os.makedirs(os.path.dirname(REPORT), exist_ok=True)
with open(REPORT, "w", encoding="utf-8") as f:
    json.dump(rep, f, indent=1)
print("MATH_SP_BUILD_OK", rep["sha256"], rep["object_count_collection"], rep["bounds_world"], rep["within_manifest_bounds"])
