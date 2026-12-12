from pathlib import Path
import bpy, json

c = bpy.data.collections["Asset_mechanical_engineering"]
objs = list(c.all_objects)
o = bpy.data.objects["ME_SP_Interior_Gatewood_Atrium_carpet"]
r = {
    "blender": bpy.app.version_string,
    "collection": c.name,
    "objects": len(objs),
    "meshes": sum(x.type == "MESH" for x in objs),
    "roots": [
        {"name": x.name, "matrix": [list(row) for row in x.matrix_world]}
        for x in objs
        if x.parent is None
    ],
    "libraries": [x.filepath for x in bpy.data.libraries],
    "unpacked_file_images": [
        {"name": x.name, "path": x.filepath}
        for x in bpy.data.images
        if x.source == "FILE" and not x.packed_file and x.filepath
    ],
    "carpet_material_slots": [x.name for x in o.data.materials],
    "carpet_polygons_by_slot": {
        str(i): sum(p.material_index == i for p in o.data.polygons)
        for i in range(len(o.data.materials))
    },
}
Path(__file__).with_name("reopen_check.json").write_text(json.dumps(r, indent=2) + "\n")
print(json.dumps(r))
