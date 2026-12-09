import bpy, json, os
from mathutils import Vector

BID = "massing_house_1089876362_14ecd2c"
BLEND = rf"C:\Users\Tobin\Documents\Blender\PurdueMap\modular\buildings\{BID}.blend"
bpy.ops.wm.open_mainfile(filepath=BLEND)

print("SCENES:", [s.name for s in bpy.data.scenes])
print("COLLECTIONS:", [c.name for c in bpy.data.collections])
print("OBJECTS:", len(bpy.data.objects))
for o in bpy.data.objects:
    print(f"  OBJ {o.name} type={o.type} parent={o.parent.name if o.parent else None} loc={tuple(round(v,4) for v in o.location)} cols={[c.name for c in o.users_collection]}")
    if o.type == "MESH":
        me = o.data
        mw = o.matrix_world
        pts = [mw @ v.co for v in me.vertices]
        xs = [p.x for p in pts]; ys = [p.y for p in pts]; zs = [p.z for p in pts]
        print(f"    verts={len(me.vertices)} faces={len(me.polygons)} mats={[m.name if m else None for m in me.materials]}")
        print(f"    bbox X=[{min(xs):.4f}, {max(xs):.4f}] Y=[{min(ys):.4f}, {max(ys):.4f}] Z=[{min(zs):.4f}, {max(zs):.4f}]")
        zmin = min(zs)
        base_pts = sorted({(round(p.x, 4), round(p.y, 4)) for p in pts if abs(p.z - zmin) < 0.05})
        print(f"    base_z={zmin:.4f} unique_base_xy({len(base_pts)}): {base_pts}")
        top_zs = sorted({round(p.z, 3) for p in pts})
        print(f"    unique_z({len(top_zs)}): {top_zs[:25]}")
