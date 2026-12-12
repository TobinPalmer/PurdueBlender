"""Apply r08 to exact r07: python Blender -b r07.blend --python build_r08.py."""

import bpy, bmesh, hashlib, sys
from pathlib import Path
from mathutils import Matrix

output = Path(sys.argv[sys.argv.index("--") + 1]).resolve()
if output == Path(bpy.data.filepath).resolve():
    raise ValueError("Use a separate output path for r08.")
p = bpy.data.filepath
assert (
    hashlib.sha256(open(p, "rb").read()).hexdigest()
    == "8ca98ad1bf8d2ee2c8aa38497a43d2869b921c6b20f61d00485a099fbe47e1c6"
)
o = bpy.data.objects["High-bay | round high-bay pendants"]
assert not o.modifiers and all(
    abs(a - b) < 1e-6
    for row1, row2 in zip(o.matrix_world, Matrix.Identity(4))
    for a, b in zip(row1, row2)
)
bm = bmesh.new()
bm.from_mesh(o.data)
bm.verts.ensure_lookup_table()
seen = set()
n = 0
for v in bm.verts:
    if v.index in seen:
        continue
    stack = [v]
    seen.add(v.index)
    vs = []
    while stack:
        u = stack.pop()
        vs.append(u)
        for e in u.link_edges:
            w = e.other_vert(u)
            if w.index not in seen:
                seen.add(w.index)
                stack.append(w)
    zmin = min(v.co.z for v in vs)
    zmax = max(v.co.z for v in vs)
    yc = (min(v.co.y for v in vs) + max(v.co.y for v in vs)) / 2
    stem = zmin > 7.98
    for w in vs:
        if not stem or w.co.z < zmax - 0.001:
            w.co.z -= 0.10
        if abs(yc - 5.8) < 0.001:
            w.co.y += 0.10
    n += 1
assert n == 81, n
bm.to_mesh(o.data)
bm.free()
o.data.update()
# The cam68 view shows a pale metal top over the entrance. Ray tests show
# the low projection coping, not the inset roof, occupies the visible strip.
# Reassign only its low faces; main-roof coping keeps its dark material.
co = bpy.data.objects["Exterior | parapet coping"]
mesh = co.data
silver = bpy.data.materials["LMBS satin silver entrance rainscreen"]
mesh.materials.append(silver)
changed = 0
for face in mesh.polygons:
    if max((co.matrix_world @ mesh.vertices[i].co).z for i in face.vertices) < 9.1:
        face.material_index = len(mesh.materials) - 1
        changed += 1
assert changed == 46, changed
bpy.ops.wm.save_as_mainfile(filepath=str(output), compress=True)
