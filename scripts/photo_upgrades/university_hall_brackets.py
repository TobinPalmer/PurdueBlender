"""Replace the block-form eave brackets with stepped profiles from MSKTD view A."""
from pathlib import Path
import hashlib
import sys

import bmesh
import bpy
from mathutils import Vector

src, dst = map(Path, sys.argv[-2:])
assert src.resolve() != dst.resolve()
assert hashlib.sha256(src.read_bytes()).hexdigest() == (
    'fd8f0fc8c33200366b0fbeceb54c78e5500e94b985d2c851e126a01b34c6f1c9'
)
bpy.ops.wm.open_mainfile(filepath=str(src), load_ui=False, use_scripts=False)
mesh = bpy.data.objects['Ext_Cornice'].data
assert mesh.users == 1 and len(mesh.vertices) == 3680
bm = bmesh.new()
bm.from_mesh(mesh)
# The cornice strips have open borders. Preserve their exact edge set.
borders = {e for e in bm.edges if not e.is_manifold or not e.is_contiguous}
old = list(bm.verts)[1280:]
assert len(old) == 100 * 24
up = Vector((0, 0, 1))

# Heights above the existing toe, projection and width in meters.
# A shows four stepped lobes tapering toward the brick, then a swept return.
profile = [(0, .11, .103)]
for j in range(4):
    for h, depth, width in ((.009, .132, .122), (.026, .158, .143),
                            (.056, .166, .146), (.074, .154, .132),
                            (.088, .125, .114)):
        profile.append((j * .09 + h, depth + j * .021, width))
profile.extend([(.385, .194, .119), (.414, .213, .127), (.449, .25, .131),
                (.487, .313, .132), (.512, .386, .137), (.516, .449, .139),
                (.542, .449, .139), (.553, .493, .148), (.598, .493, .148),
                (.61, .519, .157), (.66, .519, .157)])

for i in range(0, len(old), 24):
    def center(offset):
        return sum((v.co for v in old[i+offset:i+offset+8]), Vector()) / 8

    out = center(0) - center(16)
    out.z = 0
    assert .17 < out.length < .19
    out.normalize()
    across = up.cross(out)
    base = center(16) - .058 * out - .11 * up
    rings = []
    for h, depth, width in profile:
        rings.append([bm.verts.new(base + h * up + x * out + y * width * across)
                      for x, y in ((0, -.5), (depth, -.5), (depth, .5), (0, .5))])
    bm.faces.new(rings[0][::-1])
    for a, b in zip(rings, rings[1:]):
        for k in range(4):
            bm.faces.new((a[k-1], a[k], b[k], b[k-1]))
    bm.faces.new(rings[-1])

bmesh.ops.delete(bm, geom=old, context='VERTS')
bm.normal_update()
assert {e for e in bm.edges if not e.is_manifold or not e.is_contiguous} == borders
assert min(f.calc_area() for f in bm.faces) > 1e-8
bm.to_mesh(mesh)
bm.free()
mesh.update()
assert not mesh.validate()
bpy.ops.wm.save_as_mainfile(filepath=str(dst), compress=True)
