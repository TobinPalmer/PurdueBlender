import bpy, json, hashlib
from mathutils import Vector
from pathlib import Path

s = bpy.context.scene
d = bpy.context.evaluated_depsgraph_get()
zs = []
hits = {}
for i in range(17):
    for j in range(81):
        x = -761.34 + i * 0.095
        y = -477.62 + j * 0.002
        ok, p, n, idx, o, m = s.ray_cast(
            d, Vector((x, y, 5.7)), Vector((0, 0, -1)), distance=1.3
        )
        zs.append(round(p.z, 5) if ok else None)
        if ok:
            hits[o.name] = hits.get(o.name, 0) + 1
obstructions = []
for x in [-761.3, -761.1, -760.9, -760.7, -760.5, -760.3, -760.1, -759.9]:
    for z in [4.63, 5.0, 5.5, 6.0]:
        ok, p, n, idx, o, m = s.ray_cast(
            d, Vector((x, -477.25, z)), Vector((0, -1, 0)), distance=0.55
        )
        if ok:
            obstructions.append([x, z, o.name, round(p.y, 4)])
asset = Path(bpy.data.filepath)
out = {
    "version": bpy.app.version_string,
    "sha256": hashlib.sha256(asset.read_bytes()).hexdigest(),
    "sample_count": len(zs),
    "misses": zs.count(None),
    "z_values": sorted(set(z for z in zs if z is not None)),
    "hits": hits,
    "obstructions": obstructions,
    "collections": [c.name for c in bpy.data.collections],
    "images": [
        {"name": i.name, "path": i.filepath, "packed": bool(i.packed_file)}
        for i in bpy.data.images
        if i.source == "FILE"
    ],
    "libraries": [l.filepath for l in bpy.data.libraries],
    "frame_object": {
        "exists": bool(bpy.data.objects.get("Mann_R03_Stair_Panel_Frames")),
        "vertices": len(bpy.data.objects["Mann_R03_Stair_Panel_Frames"].data.vertices),
    },
}
Path(__file__).with_name("independent_probe.json").write_text(json.dumps(out, indent=2))
print(json.dumps(out))
