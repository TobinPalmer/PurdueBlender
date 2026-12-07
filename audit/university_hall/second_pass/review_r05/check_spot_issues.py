import bpy, mathutils

bpy.ops.wm.open_mainfile(filepath="modular/buildings/university_hall.blend")

def bbox(obj):
    pts = [obj.matrix_world @ mathutils.Vector(c) for c in obj.bound_box]
    return (
        [round(min(p.x for p in pts), 3), round(min(p.y for p in pts), 3), round(min(p.z for p in pts), 3)],
        [round(max(p.x for p in pts), 3), round(max(p.y for p in pts), 3), round(max(p.z for p in pts), 3)],
    )

print("=== 1. CLASSROOM DOORWAY / WAINSCOT NEAR Y=-10.5..-13.5 Z=3.8..7.5 ===")
for o in bpy.data.objects:
    if o.type != 'MESH': continue
    mn, mx = bbox(o)
    if mx[1] > -13.2 and mn[1] < -11.5 and mx[2] > 3.8 and mn[2] < 7.0:
        if any(k in o.name.lower() for k in ['wain', 'wall', 'door', 'trim', 'corridor', 'class', 'f1']):
            print(f"  {o.name}: min={mn} max={mx}")

print("=== 2. CURVED SOFAS ===")
for o in bpy.data.objects:
    if o.type != 'MESH': continue
    if 'sofa' in o.name.lower() or 'ochre' in o.name.lower() or 'lounge' in o.name.lower():
        mn, mx = bbox(o)
        if 'sofa' in o.name.lower() or (mx[2] - mn[2] < 1.5 and ('ochre' in o.name.lower() or 'lounge' in o.name.lower())):
            me = o.data
            # Check face normals Z sign or inverted normals
            neg_z = sum(1 for p in me.polygons if p.normal.z < -0.5)
            pos_z = sum(1 for p in me.polygons if p.normal.z > 0.5)
            mats = [m.name if m else None for m in me.materials]
            print(f"  {o.name}: min={mn} max={mx} polys={len(me.polygons)} posZ={pos_z} negZ={neg_z} mats={mats}")

print("=== 3. GROUND RESTROOMS (X=-16..-9, Y=-9..5, Z=0..3.6) ===")
for o in bpy.data.objects:
    if o.type != 'MESH': continue
    mn, mx = bbox(o)
    if mn[0] < -8.0 and mx[0] > -16.5 and mn[1] < 5.0 and mx[1] > -9.0 and mn[2] < 3.6 and mx[2] > 0.0:
        if any(k in o.name.lower() for k in ['rest', 'wc', 'bath', 'toilet', 'sink', 'stall', 'mirror', 'vanity', 'f0', 'cust', 'elev']):
            print(f"  {o.name}: min={mn} max={mx} mats={[m.name if m else None for m in o.data.materials]}")

print("=== 4. SPIRE TOWER GABLE / EAVES (Z > 15.0, Y < -4.0) ===")
for o in bpy.data.objects:
    if o.type != 'MESH': continue
    mn, mx = bbox(o)
    if mx[2] > 15.0 and mn[1] < -4.0 and mx[0] > -6.0:
        print(f"  {o.name}: min={mn} max={mx}")
