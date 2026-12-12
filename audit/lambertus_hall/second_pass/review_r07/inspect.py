import bpy, json, hashlib
from mathutils import Vector
from pathlib import Path

p = Path(__file__).with_name("inspection.json")
dg = bpy.context.evaluated_depsgraph_get()


def bounds(o, evaluated=False):
    o = o.evaluated_get(dg) if evaluated else o
    pts = [o.matrix_world @ Vector(v) for v in o.bound_box]
    return [
        [round(min(v[i] for v in pts), 4) for i in range(3)],
        [round(max(v[i] for v in pts), 4) for i in range(3)],
    ]


objs = []
for o in bpy.data.objects:
    if o.type != "MESH":
        continue
    mats = [x.name for x in o.data.materials if x]
    if (
        any(
            s in o.name.lower()
            for s in ["deck", "projection roof", "surround", "spiral duct", "high-bay"]
        )
        or "LMBS exterior glass" in mats
    ):
        objs.append(
            dict(
                name=o.name,
                materials=mats,
                raw=bounds(o),
                evaluated=bounds(o, True),
                vertices=len(o.data.vertices),
            )
        )
result = dict(
    version=bpy.app.version_string,
    filepath=bpy.data.filepath,
    scene=bpy.context.scene.name,
    collections=[c.name for c in bpy.data.collections],
    libraries=[x.filepath for x in bpy.data.libraries],
    external_images=[
        i.filepath for i in bpy.data.images if i.source == "FILE" and not i.packed_file
    ],
    objects=objs,
)
with open(p, "w") as f:
    json.dump(result, f, indent=2)
print("REVIEW_INSPECT_WRITTEN", p)
