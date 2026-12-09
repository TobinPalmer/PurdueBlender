import bpy, json, os
from mathutils import Vector

ASSET = "massing_crosswalk_commons_7c01ecd"
BLEND = rf"C:\Users\Tobin\Documents\Blender\PurdueMap\modular\buildings\{ASSET}.blend"
OUT = rf"C:\Users\Tobin\Documents\Blender\PurdueMap\audit\{ASSET}\second_pass\sources\baseline_blend_info.json"
os.makedirs(os.path.dirname(OUT), exist_ok=True)

bpy.ops.wm.open_mainfile(filepath=BLEND)
info = {
    "scenes": [s.name for s in bpy.data.scenes],
    "collections": [c.name for c in bpy.data.collections],
    "objects": [],
    "footprint_xy": [],
}
all_pts = []
for o in bpy.data.objects:
    rec = {"name": o.name, "type": o.type, "loc": [round(v, 4) for v in o.location]}
    if o.type == "MESH":
        me = o.data
        mw = o.matrix_world
        pts = [mw @ v.co for v in me.vertices]
        all_pts.extend(pts)
        rec["verts"] = len(me.vertices)
        rec["polys"] = len(me.polygons)
        rec["bounds"] = {
            "x": [round(min(p.x for p in pts), 4), round(max(p.x for p in pts), 4)],
            "y": [round(min(p.y for p in pts), 4), round(max(p.y for p in pts), 4)],
            "z": [round(min(p.z for p in pts), 4), round(max(p.z for p in pts), 4)],
        }
        # Extract lowest-Z ring vertices for footprint reference
        zmin = min(p.z for p in pts)
        low = [(round(p.x, 4), round(p.y, 4)) for p in pts if abs(p.z - zmin) < 0.15]
        # deduplicate preserving order
        seen, uniq = set(), []
        for xy in low:
            if xy not in seen:
                seen.add(xy)
                uniq.append(xy)
        info["footprint_xy"] = uniq
    info["objects"].append(rec)

if all_pts:
    info["world_bounds"] = {
        "x": [round(min(p.x for p in all_pts), 4), round(max(p.x for p in all_pts), 4)],
        "y": [round(min(p.y for p in all_pts), 4), round(max(p.y for p in all_pts), 4)],
        "z": [round(min(p.z for p in all_pts), 4), round(max(p.z for p in all_pts), 4)],
    }
open(OUT, "w", encoding="utf-8").write(json.dumps(info, indent=2))
print("SAVED", OUT)
print(json.dumps({k: v for k, v in info.items() if k != "footprint_xy"}, indent=2))
print("LOW_VERTS_COUNT:", len(info["footprint_xy"]))
