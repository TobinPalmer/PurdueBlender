"""Blender --python university_lutheran_cushions.py -- SOURCE.blend OUTPUT.blend.

Compare the lounge groups in cc_lutheran_3. The widths and colors are estimates.
"""

import hashlib
import sys
from pathlib import Path
import bpy
import bmesh


src, dst = map(Path, sys.argv[-2:])
assert src.resolve() != dst.resolve()
assert (
    hashlib.sha256(src.read_bytes()).hexdigest()
    == "fae297ef3fe0ca13e218a51ea63b3894f635f853234b82a9d53cda1f6561df80"
)
bpy.ops.wm.open_mainfile(filepath=str(src), load_ui=False, use_scripts=False)


def islands(bm, index):
    for f in bm.faces:
        if f.tag or f.material_index != index:
            continue
        queue = [f]
        faces = []
        vertices = set()
        while queue:
            face = queue.pop()
            if face.tag:
                continue
            face.tag = True
            faces.append(face)
            vertices.update(face.verts)
            for edge in face.edges:
                queue.extend(edge.link_faces)
        zs = [v.co.z for v in vertices]
        yield faces, vertices, (round(min(zs), 3), round(max(zs), 3))


def finish(mesh, bm):
    bm.normal_update()
    bm.to_mesh(mesh)
    bm.free()
    assert not mesh.validate()


mesh = bpy.data.objects["ULu_Interior_Floor1_FuelCafe"].data
bm = bmesh.new()
bm.from_mesh(mesh)
index = mesh.materials.find("ULu_Cafe_Loop_Weave")
assert index >= 0
fabric = mesh.materials[index].copy()
fabric.name = "ULu_Cafe_CreamSeat_FineWeave"
mesh.materials.append(fabric)
tree = fabric.node_tree
cells = tree.nodes["Voronoi Texture"]
cells.inputs["Scale"].default_value = 14.5
cells.inputs["Randomness"].default_value = 0.47
cells.inputs["Smoothness"].default_value = 0.28
ramp = tree.nodes["Color Ramp"].color_ramp
for stop, rgb in zip(
    ramp.elements,
    [
        (0.05, 0.036, 0.023),
        (0.068, 0.052, 0.041),
        (0.32, 0.235, 0.145),
        (0.19, 0.142, 0.105),
        (0.039, 0.031, 0.025),
        (0.115, 0.084, 0.062),
    ],
    strict=True,
):
    stop.color = (*rgb, 1)
# The cream settee is the sole positive-X lounge back.
changed = 0
for faces, vs, span in islands(bm, index):
    if min(v.co.x for v in vs) > 0:
        assert len(vs) == 280 and span == (0.467, 0.837)
        for f in faces:
            f.material_index = len(mesh.materials) - 1
        changed += 1
assert changed == 1

# Apply different corner radii to the upholstered bases, cushions and seams.
# Keep the original support planes and leave the counter stools unchanged.
counts = []
for mat in (11, 12):
    groups = {(0.133, 0.323): [], (0.336, 0.461): [], (0.452, 0.474): []}
    for faces, vs, span in islands(bm, mat):
        if span in groups:
            assert len(vs) == 8
            groups[span].extend(vs)
    counts.append([len(v) // 8 for v in groups.values()])
    for vs, radius in zip(groups.values(), (0.026, 0.022, 0.008), strict=True):
        if radius == 0.026:
            # Extend the deck to meet the cushion underside.
            for v in vs:
                if v.co.z > 0.3:
                    v.co.z = 0.3355
        edges = {e for v in vs for e in v.link_edges}
        result = bmesh.ops.bevel(
            bm,
            geom=vs + list(edges),
            offset=radius,
            segments=4,
            material=mat,
            affect="EDGES",
        )
        assert all(f.material_index == mat for f in result["faces"])
assert counts == [[6, 8, 8], [1, 2, 2]], counts
finish(mesh, bm)
bpy.ops.wm.save_as_mainfile(filepath=str(dst), compress=True)
