import bpy, sys, json, hashlib, os, collections
from pathlib import Path

baseline, output = (Path(arg).resolve() for arg in sys.argv[sys.argv.index("--") + 1 :])
with baseline.open("rb") as stream:
    assert (
        hashlib.file_digest(stream, "sha256").hexdigest()
        == "d62f137c5170d21b3edeb5441a416f079180104f54052661e5e2f8b5e00e4187"
    )
p = str(baseline)


def key(f, m):
    return (
        m.materials[f.material_index].name.removesuffix(".001"),
        tuple(sorted(tuple(round(v, 5) for v in m.vertices[i].co) for i in f.vertices)),
    )


fresh_libs = len(bpy.data.libraries)
names = ["Windsor_Interior_Walls_Floors", "Windsor_Interior_Furniture"]
current = {n: bpy.data.objects[n].data for n in names}
with bpy.data.libraries.load(p, link=False) as (src, dst):
    dst.meshes = list(names)
results = {}
for n, base in zip(names, dst.meshes):
    a = collections.Counter(key(f, base) for f in base.polygons)
    b = collections.Counter(key(f, current[n]) for f in current[n].polygons)
    results[n] = {
        "r04_faces": len(base.polygons),
        "candidate_faces": len(current[n].polygons),
        "missing_from_candidate": sum((a - b).values()),
        "added_to_candidate": sum((b - a).values()),
    }
assert (
    results[names[0]]["missing_from_candidate"] == 0
    and results[names[0]]["added_to_candidate"] == 0
)
assert (
    results[names[1]]["missing_from_candidate"] == 12763
    and results[names[1]]["added_to_candidate"] == 0
)
report = {
    "filepath": bpy.data.filepath,
    "version": bpy.app.version_string,
    "asset_collections": [
        c.name
        for c in bpy.data.collections
        if "massing_windsor_halls_80aeb51" in c.name
    ],
    "linked_libraries": fresh_libs,
    "unpacked_file_images": [
        i.name for i in bpy.data.images if i.source == "FILE" and not i.packed_file
    ],
    "comparison": results,
}
print(json.dumps(report, indent=2), flush=True)
assert (
    report["asset_collections"]
    and report["linked_libraries"] == 0
    and not report["unpacked_file_images"]
)
with open(output, "w") as f:
    json.dump(report, f, indent=2)
