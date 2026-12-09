import bpy, json, sys
a = sys.argv[sys.argv.index("--") + 1:]
ring = json.load(open(a[0]))["ring"]
sh = bpy.data.objects["Lambertus Hall | GIS perimeter shell"]
W = [sh.matrix_world @ v.co for v in sh.data.vertices]
zs = sorted({round(w.z, 2) for w in W})
print("RVP zlevels", zs[:40])
for i, q in enumerate(ring):
    b = min(((w.x - q[0]) ** 2 + (w.y - q[1]) ** 2) ** 0.5 for w in W if abs(w.z) < 0.05) if any(abs(w.z) < 0.05 for w in W) else -1
    b2 = min(((w.x - q[0]) ** 2 + (w.y - q[1]) ** 2) ** 0.5 for w in W)
    if b2 > 0.05 or b > 0.05:
        print("RVP ring", i, q, "z0:", round(b, 3), "any:", round(b2, 3))
# other perimeter-like objects
for o in bpy.data.collections["Asset_lambertus_hall"].all_objects:
    if o.type == "MESH" and ("shell" in o.name.lower() or "notch" in o.name.lower() or "brick" in o.name.lower()):
        print("RVP obj", o.name, len(o.data.vertices))
