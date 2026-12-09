import json, os, math
import bpy

BID = "massing_house_301841330_f58ae87"
ROOT = r"C:\Users\Tobin\Documents\Blender\PurdueMap"
m = json.load(open(os.path.join(ROOT, "modular", "manifest.json")))
orig = m["origin"]
for k in ("assets", "massing_assets", "detailed_assets"):
    for it in m.get(k, []):
        if isinstance(it, dict) and BID in json.dumps(it):
            print("MANIFEST:", json.dumps(it, indent=2))

bp = os.path.join(ROOT, "modular", "buildings", f"{BID}.blend")
bpy.ops.wm.open_mainfile(filepath=bp)
print("SCENE:", bpy.context.scene.name)
for c in bpy.data.collections:
    print("COL:", c.name, [o.name for o in c.objects])
for o in bpy.data.objects:
    print("OBJ:", o.name, o.type, tuple(round(v, 4) for v in o.location), "parent=", o.parent.name if o.parent else None)
    if o.type == "MESH":
        mw = o.matrix_world
        pts = [mw @ v.co for v in o.data.vertices]
        xs = [p.x for p in pts]; ys = [p.y for p in pts]; zs = [p.z for p in pts]
        cx = 0.5 * (min(xs) + max(xs)); cy = 0.5 * (min(ys) + max(ys))
        lat = orig["lat"] + cy / orig["latitude_to_meters"]
        lon = orig["lon"] + cx / orig["longitude_to_meters"]
        print(f"  BOUNDS X=[{min(xs):.4f},{max(xs):.4f}] Y=[{min(ys):.4f},{max(ys):.4f}] Z=[{min(zs):.4f},{max(zs):.4f}]")
        print(f"  CENTER=({cx:.4f}, {cy:.4f}) LATLON=({lat:.6f}, {lon:.6f}) V={len(pts)} F={len(o.data.polygons)}")
        base = sorted(set((round(p.x, 4), round(p.y, 4)) for p in pts if p.z < min(zs) + 0.25))
        print(f"  BASE_PTS ({len(base)}):", base)
