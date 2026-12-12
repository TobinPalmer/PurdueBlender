import bpy, json, collections, sys

m = bpy.data.objects["Windsor_Interior_Furniture"].data
parent = list(range(len(m.vertices)))


def find(x):
    while parent[x] != x:
        parent[x] = parent[parent[x]]
        x = parent[x]
    return x


def union(a, b):
    a = find(a)
    b = find(b)
    if a != b:
        parent[b] = a


for e in m.edges:
    union(*e.vertices)
parts = collections.defaultdict(list)
for p in m.polygons:
    parts[find(p.vertices[0])].append(p)
rows = []
for fs in parts.values():
    ids = {v for f in fs for v in f.vertices}
    coords = [m.vertices[v].co for v in ids]
    lo = [min(v[i] for v in coords) for i in range(3)]
    hi = [max(v[i] for v in coords) for i in range(3)]
    if (
        hi[0] < -15.6
        or lo[0] > 12.4
        or hi[1] < 22
        or lo[1] > 35.5
        or hi[2] < 0.3
        or lo[2] > 7.1
    ):
        continue
    mats = collections.Counter(
        m.materials[f.material_index].name if m.materials[f.material_index] else ""
        for f in fs
    )
    rows.append(
        {
            "faces": len(fs),
            "min": [round(x, 3) for x in lo],
            "max": [round(x, 3) for x in hi],
            "materials": dict(mats),
            "first_face": fs[0].index,
        }
    )
rows.sort(key=lambda x: -x["faces"])
with open(sys.argv[sys.argv.index("--") + 1], "w") as f:
    json.dump({"file": bpy.data.filepath, "components": rows}, f, indent=2)
