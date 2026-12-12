import bpy, json
from mathutils import Vector

s = bpy.context.scene
d = bpy.context.evaluated_depsgraph_get()
ok, p, n, i, o, m = s.ray_cast(
    d, Vector((-759.9, -477.25, 5)), Vector((0, -1, 0)), distance=0.55
)
print("RAY", ok, tuple(p), o.name, i)
if ok:
    e = o.evaluated_get(d)
    mesh = e.to_mesh()
    poly = mesh.polygons[i]
    print(
        "FACE",
        poly.material_index,
        mesh.materials[poly.material_index].name,
        [
            tuple(round(x, 4) for x in (o.matrix_world @ mesh.vertices[v].co))
            for v in poly.vertices
        ],
    )
    e.to_mesh_clear()
for name in ["MANN_Brick_Red", "Tex_F2_Geo_Carpet"]:
    mat = bpy.data.materials[name]
    print("MATERIAL", name)
    for n in mat.node_tree.nodes:
        print(
            n.name,
            n.bl_idname,
            [
                (x.name, str(x.default_value))
                for x in n.inputs
                if x.name in ["Color1", "Color2", "Mortar", "Scale", "Base Color"]
            ],
        )
        if n.type == "TEX_IMAGE":
            print("IMAGE", n.image.name, n.image.size[:])
