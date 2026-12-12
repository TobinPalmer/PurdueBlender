import sys
import bpy, hashlib, json
from pathlib import Path

for file in sys.argv[sys.argv.index("--") + 1 :]:
    p = Path(file)
    bpy.ops.wm.open_mainfile(filepath=file)
    scene = bpy.context.scene
    mat = bpy.data.materials["TC_Roof_Shingle"]
    node = mat.node_tree.nodes["Principled BSDF"]
    root = bpy.data.objects.get("AssetRoot_massing_house_301841328_39f169f")
    coll = bpy.data.collections.get("Asset_massing_house_301841328_39f169f")
    print(
        "VERIFY",
        json.dumps(
            dict(
                path=file,
                sha256=hashlib.sha256(p.read_bytes()).hexdigest(),
                scene=scene.name,
                collection=bool(coll),
                root=bool(root),
                root_matrix=[list(r) for r in root.matrix_world],
                objects=len(bpy.data.objects),
                meshes=len(bpy.data.meshes),
                materials=len(bpy.data.materials),
                images=[
                    dict(name=i.name, path=i.filepath, packed=bool(i.packed_file))
                    for i in bpy.data.images
                ],
                external_libraries=len(bpy.data.libraries),
                specular=node.inputs["Specular IOR Level"].default_value,
                roof_mix=mat.node_tree.nodes["Mix"].inputs[0].default_value,
            )
        ),
    )
