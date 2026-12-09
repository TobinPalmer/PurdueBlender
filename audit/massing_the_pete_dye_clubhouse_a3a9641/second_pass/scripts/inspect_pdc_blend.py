"""Dump exact scene, collection, objects & footprint vertices from existing Pete Dye Clubhouse .blend."""
import json
import bpy
from pathlib import Path

BID = "massing_the_pete_dye_clubhouse_a3a9641"
OUT = Path(r"C:\Users\Tobin\Documents\Blender\PurdueMap\audit") / BID / "second_pass" / "sources" / "baseline_blend_info.json"
OUT.parent.mkdir(parents=True, exist_ok=True)

info = {
    "scenes": [s.name for s in bpy.data.scenes],
    "active_scene": bpy.context.scene.name,
    "collections": [c.name for c in bpy.data.collections],
    "objects": [],
}
for ob in bpy.data.objects:
    rec = {
        "name": ob.name,
        "type": ob.type,
        "location": [round(x, 6) for x in ob.location],
        "rotation_euler": [round(x, 6) for x in ob.rotation_euler],
        "scale": [round(x, 6) for x in ob.scale],
        "collections": [c.name for c in ob.users_collection],
    }
    if ob.type == "MESH":
        mw = ob.matrix_world
        wpts = [mw @ v.co for v in ob.data.vertices]
        xs = [p.x for p in wpts]
        ys = [p.y for p in wpts]
        zs = [p.z for p in wpts]
        zmin = min(zs)
        bottom_xy = []
        for p in wpts:
            if abs(p.z - zmin) < 0.05:
                xy = (round(p.x, 6), round(p.y, 6))
                if xy not in bottom_xy:
                    bottom_xy.append(xy)
        rec["verts"] = len(wpts)
        rec["faces"] = len(ob.data.polygons)
        rec["bounds_min"] = [round(min(xs), 6), round(min(ys), 6), round(zmin, 6)]
        rec["bounds_max"] = [round(max(xs), 6), round(max(ys), 6), round(max(zs), 6)]
        rec["bottom_xy"] = bottom_xy
        # Extract ordered bottom boundary polygon if simple prism
        bot_faces = [f for f in ob.data.polygons if all(abs((mw @ ob.data.vertices[vi].co).z - zmin) < 0.05 for vi in f.vertices)]
        if bot_faces:
            bf = max(bot_faces, key=lambda f: f.area)
            rec["bottom_ring_ordered"] = [
                [round((mw @ ob.data.vertices[vi].co).x, 6), round((mw @ ob.data.vertices[vi].co).y, 6)]
                for vi in bf.vertices
            ]
    info["objects"].append(rec)

OUT.write_text(json.dumps(info, indent=2))
print(json.dumps(info, indent=2))
