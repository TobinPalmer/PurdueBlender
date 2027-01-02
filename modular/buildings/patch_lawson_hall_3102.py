"""Room 3102: close the hollow square. The Gibraltar Design photo of 3102 shows a
table and a row of six chairs along the whiteboard wall, which the model lacked.
  blender -b modular/buildings/lawson_hall.blend --python modular/buildings/patch_lawson_hall_3102.py
"""
import bpy, bmesh
from mathutils import Vector, Matrix

MARK = "north_table_added"
top = bpy.data.objects["Refinement 3102 Tabletop Cherry"]
if not top.get(MARK):
    def islands(o):
        bm = bmesh.new(); bm.from_mesh(o.data); seen = set(); out = []
        for v in bm.verts:
            if v in seen: continue
            st = [v]; seen.add(v); comp = []
            while st:
                a = st.pop(); comp.append(a)
                for e in a.link_edges:
                    b = e.other_vert(a)
                    if b not in seen: seen.add(b); st.append(b)
            lo = Vector([min(p.co[i] for p in comp) for i in range(3)])
            hi = Vector([max(p.co[i] for p in comp) for i in range(3)])
            out.append(((lo + hi) / 2, hi - lo, comp))
        return bm, out

    def copy(o, pick, mat):
        bm, parts = islands(o)
        n = 0
        for c, size, comp in parts:
            if not pick(c, size): continue
            vs = set(comp)
            geom = list(vs) + list({e for v in vs for e in v.link_edges}) + list({f for v in vs for f in v.link_faces})
            dup = bmesh.ops.duplicate(bm, geom=geom)
            new = [g for g in dup["geom"] if isinstance(g, bmesh.types.BMVert)]
            bmesh.ops.transform(bm, matrix=mat(c), verts=new)
            n += 1
        bm.to_mesh(o.data); o.data.update()
        print(o.name, n)
        return n

    DY = 7.0  # south table (y -40.6..-39.87) to the whiteboard side (y -33.6..-32.87)
    # south cross table of room 3102A
    _, tops = islands(top)
    c, size, _ = next(p for p in tops if p[1].x > 5 and p[0].x < -6)
    x0, x1, y0, y1 = c.x - size.x / 2, c.x + size.x / 2, c.y - size.y / 2, c.y + size.y / 2
    copy(top, lambda p, s: s.x > 5 and p.x < -6, lambda p: Matrix.Translation((0, DY, 0)))
    copy(bpy.data.objects["Refinement 3102 Table legs Walnut"],
         lambda p, s: x0 <= p.x <= x1 and y0 <= p.y <= y1, lambda p: Matrix.Translation((0, DY, 0)))

    # six of the eight south chairs, turned to face back across the table
    _, seats = islands(bpy.data.objects["Refinement 3102 Leather seat Bronze frames"])
    row = sorted((p[0] for p in seats if p[0].y < y0 and x0 <= p[0].x <= x1), key=lambda v: v.x)[1:7]
    assert len(row) == 6
    mid = (y0 + y1) / 2
    for part in ("Arm Bronze frames", "Leather back Bronze frames", "Leather seat Bronze frames",
                 "Star foot Bronze frames", "Support Stainless"):
        def chair(p):
            return next((s for s in row if abs(p.x - s.x) < 0.33 and abs(p.y - s.y) < 0.45), None)
        def mat(p, chair=chair):
            s = chair(p)
            target = Vector((s.x, mid + DY + (mid - s.y), 0))
            return (Matrix.Translation(target) @ Matrix.Rotation(3.141592653589793, 4, "Z")
                    @ Matrix.Translation((-s.x, -s.y, 0)))
        copy(bpy.data.objects["Refinement 3102 " + part], lambda p, s, chair=chair: chair(p) is not None, mat)
    top[MARK] = True
    bpy.ops.wm.save_mainfile(compress=True)
