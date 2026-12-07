# lawson_hall builder diagnostic (express lane, no render, no save): runs the exterior part builders P1/P2/P3 and
# the letters into an empty scene, then reports exceptions and per-object stats (bounds, faces, zero-area faces,
# materials). Never opens or saves the asset.
# run_blender.py --building lawson_hall --quick -- --python <this> -- <ABS out.json>
import sys, os, json, importlib, traceback
import bpy
from mathutils import Vector

WC = r"C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\PurdueBlender-next30"
SP = os.path.join(WC, "modular", "buildings", "second_pass")
if SP not in sys.path:
    sys.path.insert(0, SP)
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = argv[0]
res = {"ok": False}
try:
    L = importlib.import_module("build_lawson_hall_lib")
    import build_lawson_hall_p1_walls as P1
    import build_lawson_hall_p2_se as P2
    import build_lawson_hall_p3_misc as P3
    for m in (P1, P2, P3):
        m.L = L
    REP = {"revision": "diag", "deleted": [], "shifts": [], "audit": [], "lights": [], "notes": []}
    coll = bpy.data.collections.new("Asset_lawson_hall")
    bpy.context.scene.collection.children.link(coll)
    root = bpy.data.objects.new("AssetRoot_lawson_hall", None)
    coll.objects.link(root)
    mats = P1.make_mats()
    P2.add_mats(mats)
    L.ACC.clear(); del L.OPEN[:]
    stage = "P1"; ctx = P1.build(REP)
    stage = "P2"; P2.build(ctx, REP)
    stage = "P3"; P3.build(ctx, REP)
    stage = "flush"; made = L.flush(coll, root, mats)
    stage = "letters"; made += P2.letters(coll, root, mats, REP)
    bpy.context.view_layer.update()
    st, gmin, gmax = [], [1e9] * 3, [-1e9] * 3
    for o in made:
        if o.type != "MESH":
            st.append({"name": o.name, "type": o.type}); continue
        me = o.data
        bb = [o.matrix_world @ Vector(c) for c in o.bound_box]
        mn = [min(v[i] for v in bb) for i in range(3)]
        mx = [max(v[i] for v in bb) for i in range(3)]
        gmin = [min(a, b) for a, b in zip(gmin, mn)]; gmax = [max(a, b) for a, b in zip(gmax, mx)]
        st.append({"name": o.name, "faces": len(me.polygons), "verts": len(me.vertices),
                   "zero_area": sum(1 for p in me.polygons if p.area < 1e-8),
                   "min": [round(v, 3) for v in mn], "max": [round(v, 3) for v in mx],
                   "mats": sorted({m.name for m in me.materials if m})})
    res.update(ok=True, n=len(made), bounds=[[round(v, 3) for v in gmin], [round(v, 3) for v in gmax]],
               below_grade=[s["name"] for s in st if s.get("min", [0, 0, 0])[2] < -1e-4],
               zero_area=[(s["name"], s["zero_area"]) for s in st if s.get("zero_area")],
               notes=REP.get("notes"), objects=st)
except Exception:
    res["stage"] = locals().get("stage", "import")
    res["traceback"] = traceback.format_exc()
with open(OUT, "w") as f:
    json.dump(res, f, indent=1)
print("LWSN_DIAG", "OK" if res["ok"] else "FAIL", res.get("stage", ""))
