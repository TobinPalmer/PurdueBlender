import bpy, json
from mathutils import Vector

cols = sorted([c for c in bpy.data.collections if not c.library and c.name != "Scene Collection"], key=lambda x: x.name)
marked = [c for c in cols if getattr(c, "asset_data", None) is not None]
imgs = [i for i in bpy.data.images if i.name not in ("Render Result", "Viewer Node") and i.source != "GENERATED"]
unpacked = [i.name for i in imgs if i.packed_file is None]
mats = [m for m in bpy.data.materials if not m.library]
translucent_mats = 0
for m in mats:
    if m.node_tree and any(n.type == "BSDF_TRANSLUCENT" for n in m.node_tree.nodes):
        translucent_mats += 1

print(f"SUMMARY total_cols={len(cols)} marked={len(marked)} imgs={len(imgs)} unpacked={len(unpacked)} mats={len(mats)} translucent_mats={translucent_mats}")
if unpacked:
    print("UNPACKED:", unpacked)

req_props = ("species_family", "botanical_name", "variant", "lod", "face_count", "asset_bounds_xyz_m", "asset_origin", "source", "license")
prop_issues = []
lod_issues = []
z_issues = []

for c in marked:
    missing = [p for p in req_props if p not in c.keys()]
    if missing:
        prop_issues.append((c.name, missing))
    faces = sum(len(o.data.polygons) for o in c.all_objects if o.type == "MESH" and o.data)
    xs, ys, zs = [], [], []
    for o in c.all_objects:
        if o.type == "MESH" and o.data and len(o.data.vertices) > 0:
            mw = o.matrix_world
            for pt in o.bound_box:
                w = mw @ Vector(pt)
                xs.append(w.x); ys.append(w.y); zs.append(w.z)
    min_z = round(min(zs), 4) if zs else None
    max_z = round(max(zs), 4) if zs else None
    w_xy = round(max(max(xs)-min(xs), max(ys)-min(ys)), 2) if xs else 0
    low = c.name.lower()
    if "_lod0" in low and not (20000 <= faces <= 45000):
        lod_issues.append((c.name, "LOD0", faces))
    elif "_lod1" in low and not (5000 <= faces <= 15000):
        lod_issues.append((c.name, "LOD1", faces))
    elif "_lod2" in low and not (1000 <= faces <= 3000):
        lod_issues.append((c.name, "LOD2", faces))
    if min_z is not None and (min_z > 0.03 or min_z < -0.15):
        z_issues.append((c.name, min_z, max_z))
    print(f"{c.name:34s} faces={faces:6d} z=[{min_z:7.4f}, {max_z:6.2f}] spread={w_xy:5.2f}m fam={c.get('species_family')}")

print("PROP_ISSUES:", prop_issues)
print("LOD_ISSUES_STRICT:", lod_issues)
print("Z_ISSUES:", z_issues)
