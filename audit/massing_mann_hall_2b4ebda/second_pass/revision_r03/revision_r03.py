"""Apply targeted landing joint repair to exact r02; run in Blender 5.3.
Blender -b baseline.blend --python revision_r03.py -- candidate.blend
"""

import bpy, sys
from mathutils import Vector

ob = bpy.data.objects["Mann_Int_Architecture"]
mesh = ob.data
# Per-face indices asserted against r02; change all vertices belonging to each box end.
for face, material, old_low, old_high, target in [
    (197, "MANN_Concrete", -477.50, -477.48, -477.505),
    (203, "Tex_F2_Geo_Carpet", -477.49, -477.48, -477.55),
]:
    p = mesh.polygons[face]
    assert mesh.materials[p.material_index].name == material
    changed = 0
    for idx in p.vertices:
        v = mesh.vertices[idx]
        w = ob.matrix_world @ v.co
        if old_low < w.y < old_high:
            w.y = target
            v.co = ob.matrix_world.inverted() @ w
            changed += 1
    assert changed == 4, (face, changed)
mesh.update()
# Narrow, physical metal borders surround the sloping mesh infill (P06 and
# Purdue dedication video 2:25); tubular handrails already exist above them.
# The staircase route and infill dimensions remain inferred.
import bmesh
from mathutils import Matrix

bm = bmesh.new()


def bar(a, b, r=0.018):
    a, b = Vector(a), Vector(b)
    delta = b - a
    rot = delta.to_track_quat("Z", "Y").to_matrix().to_4x4()
    transform = Matrix.Translation((a + b) * 0.5) @ rot
    bmesh.ops.create_cone(
        bm,
        cap_ends=True,
        cap_tris=False,
        segments=8,
        radius1=r,
        radius2=r,
        depth=delta.length,
        matrix=transform,
    )


def frame(a, b):
    # endpoints are lower edges of existing sloped mesh panels.
    topa = a + Vector((0, 0, 0.74))
    topb = b + Vector((0, 0, 0.74))
    for p, q in [(a, b), (topa, topb), (a, topa), (b, topb)]:
        bar(p, q)


for x in (-778.12, -776.63):
    frame(Vector((x, -471.35, 0.42)), Vector((x, -468.25, 2.46)))
for y in (-466.87, -465.38):
    frame(Vector((-776.40, y, 2.66)), Vector((-773.30, y, 4.71)))
me = bpy.data.meshes.new("Mann_R03_Stair_Panel_Frames")
bm.to_mesh(me)
bm.free()
me.materials.append(bpy.data.materials["MANN_Alum_Silver"])
obj = bpy.data.objects.new("Mann_R03_Stair_Panel_Frames", me)
# Place in the same exported collection and parent without moving world-space vertices.
hero = bpy.data.objects["Mann_Int_Rotunda_Stairs_Bridge"]
hero.users_collection[0].objects.link(obj)
if hero.parent:
    obj.parent = hero.parent
    obj.matrix_parent_inverse = hero.parent.matrix_world.inverted()
out = sys.argv[sys.argv.index("--") + 1]
bpy.ops.wm.save_as_mainfile(filepath=out, compress=True)
