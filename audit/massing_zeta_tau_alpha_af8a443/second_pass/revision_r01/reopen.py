import bpy, json, hashlib, sys

p = bpy.data.filepath
output = sys.argv[sys.argv.index("--") + 1]
a = bpy.data.collections["Asset_massing_zeta_tau_alpha_af8a443"]
shell = (
    bpy.data.objects["ZTA_Continuous_Red_Brick_Exterior_Shell"]
    if bpy.data.objects.get("ZTA_Continuous_Red_Brick_Exterior_Shell")
    else None
)
r = {
    "file_sha256": hashlib.sha256(open(p, "rb").read()).hexdigest(),
    "blender_version": bpy.app.version_string,
    "scene": bpy.context.scene.name,
    "asset_collection": a.name,
    "asset_objects_recursive": len(a.all_objects),
    "child_collections": [x.name for x in a.children],
    "libraries": [x.filepath for x in bpy.data.libraries],
    "images": [
        {"name": x.name, "packed": bool(x.packed_file), "path": x.filepath}
        for x in bpy.data.images
        if x.source == "FILE"
    ],
    "new_objects": [
        {
            "name": o.name,
            "location": list(o.location),
            "dimensions": list(o.dimensions),
            "type": o.type,
        }
        for o in a.all_objects
        if o.name.startswith("SecondPass_")
    ],
    "shell": {
        "name": shell.name,
        "matrix_world": [list(row) for row in shell.matrix_world],
        "vertices": len(shell.data.vertices),
    }
    if shell
    else None,
    "plaque_present": bool(bpy.data.objects.get("ZTA_Chapter_Name_Plaque")),
    "old_letter_present": bool(bpy.data.objects.get("ZTA_Pediment_Letters")),
}
with open(output, "w") as f:
    json.dump(r, f, indent=2)
