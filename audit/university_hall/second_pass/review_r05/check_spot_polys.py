import bpy, mathutils

bpy.ops.wm.open_mainfile(filepath="modular/buildings/university_hall.blend")

def polys_in_box(mn_pt, mx_pt, label):
    print(f"\n=== {label} ===")
    for o in bpy.data.objects:
        if o.type != 'MESH': continue
        me = o.data
        M = o.matrix_world
        hits = []
        for p in me.polygons:
            c = M @ p.center
            if mn_pt[0] <= c.x <= mx_pt[0] and mn_pt[1] <= c.y <= mx_pt[1] and mn_pt[2] <= c.z <= mx_pt[2]:
                hits.append((c, (M.to_3x3() @ p.normal).normalized(), p.area))
        if hits:
            xs = [h[0].x for h in hits]; ys = [h[0].y for h in hits]; zs = [h[0].z for h in hits]
            print(f"  {o.name}: {len(hits)} polys, X=[{min(xs):.2f},{max(xs):.2f}] Y=[{min(ys):.2f},{max(ys):.2f}] Z=[{min(zs):.2f},{max(zs):.2f}]")

# 1. South 1F classroom doorway (around Y=-12.0, X=-5..0, Z=2.7..6.0)
polys_in_box((-6.0, -12.6, 2.7), (1.0, -11.4, 5.5), "1F SOUTH CLASSROOM DOORWAY AREA")
# 1b. Compare North 1F classroom doorway (around Y=+12.5, X=-5..0, Z=2.7..6.0)
polys_in_box((-6.0, 12.0, 2.7), (1.0, 13.4, 5.5), "1F NORTH CLASSROOM DOORWAY AREA")

# 2. Ochre sofa in 1F Student Commons (check all mesh objects with 'Sofa' or 'Yellow' or 'Ochre' or in X=-6..0, Y=-8..-2, Z=2.7..4.0)
polys_in_box((-6.0, -9.0, 2.7), (0.0, -1.0, 4.0), "1F STUDENT COMMONS SOFA AREA")

# 3. Ground North restroom (X=-16..-10, Y=-1..4, Z=0.0..3.0)
polys_in_box((-16.0, -0.5, 0.05), (-10.0, 4.5, 2.5), "GROUND NORTH RESTROOM AREA")

# 4. Spire tower South gable top (X=-3..4, Y=-12..-10, Z=20.0..23.0)
polys_in_box((-3.0, -12.0, 20.0), (4.0, -10.5, 23.0), "SPIRE TOWER SOUTH GABLE TOP")
