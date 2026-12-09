import json, math, os
import bpy
from mathutils import Vector

ROOT = r"C:\Users\Tobin\Documents\Blender\PurdueMap"
BID = "massing_provenance_apartments_005_960f6b0"
BLEND = os.path.join(ROOT, "modular", "buildings", f"{BID}.blend")
MANIFEST = os.path.join(ROOT, "modular", "manifest.json")
OUT_DIR = os.path.join(ROOT, "audit", BID, "second_pass", "sources")
os.makedirs(OUT_DIR, exist_ok=True)

mdata = json.load(open(MANIFEST, "r", encoding="utf-8"))
entry = next((b for b in mdata.get("assets", mdata.get("buildings", [])) if b.get("id") == BID), None)
if entry is None and isinstance(mdata, dict):
    for k, v in mdata.items():
        if isinstance(v, list):
            for it in v:
                if isinstance(it, dict) and it.get("id") == BID:
                    entry = it
                    break

bpy.ops.wm.open_mainfile(filepath=BLEND)
info = {
    "manifest_entry": entry,
    "scenes": [s.name for s in bpy.data.scenes],
    "active_scene": bpy.context.scene.name,
    "collections": [c.name for c in bpy.data.collections],
    "objects": [],
    "bottom_ring_xy": [],
}

all_pts = []
for obj in bpy.data.objects:
    o = {"name": obj.name, "type": obj.type, "loc": [round(c, 4) for c in obj.location], "parent": obj.parent.name if obj.parent else None}
    if obj.type == "MESH":
        me = obj.data
        wverts = [obj.matrix_world @ v.co for v in me.vertices]
        xs = [p.x for p in wverts]
        ys = [p.y for p in wverts]
        zs = [p.z for p in wverts]
        o["verts"] = len(wverts)
        o["polys"] = len(me.polygons)
        o["bounds_x"] = [round(min(xs), 4), round(max(xs), 4)]
        o["bounds_y"] = [round(min(ys), 4), round(max(ys), 4)]
        o["bounds_z"] = [round(min(zs), 4), round(max(zs), 4)]
        all_pts.extend(wverts)
        # Extract lowest horizontal footprint loop
        zmin = min(zs)
        bot_v = [p for p in wverts if abs(p.z - zmin) < 0.08]
        # Unique xy within 5 cm
        uniq = []
        for p in bot_v:
            if not any(math.hypot(p.x - q[0], p.y - q[1]) < 0.05 for q in uniq):
                uniq.append([round(p.x, 4), round(p.y, 4)])
        info["bottom_ring_xy"].append({"obj": obj.name, "zmin": round(zmin, 4), "pts": uniq})
    info["objects"].append(o)

if all_pts:
    info["total_bounds"] = {
        "x": [round(min(p.x for p in all_pts), 4), round(max(p.x for p in all_pts), 4)],
        "y": [round(min(p.y for p in all_pts), 4), round(max(p.y for p in all_pts), 4)],
        "z": [round(min(p.z for p in all_pts), 4), round(max(p.z for p in all_pts), 4)],
    }

out_p = os.path.join(OUT_DIR, "baseline_blend_info.json")
with open(out_p, "w", encoding="utf-8") as f:
    json.dump(info, f, indent=2)
print(json.dumps(info, indent=2))
