import bpy, collections, json, hashlib, sys, textwrap, os
from pathlib import Path

root = Path(__file__).resolve().parent
source_dir = root.parent / "scripts"
r04, r05, r06, output = sys.argv[sys.argv.index("--") + 1 :]
paths = {"r04": r04, "r05": r05, "r06": r06}


def key(poly, mesh):
    return tuple(
        sorted(tuple(round(x, 4) for x in mesh.vertices[i].co) for i in poly.vertices)
    )


allcounts = {}
out = {}
for rev, path in paths.items():
    bpy.ops.wm.open_mainfile(filepath=path)
    meshes = {}
    issues = []
    for o in bpy.data.objects:
        if o.type != "MESH":
            continue
        m = o.data
        counts = collections.Counter(key(f, m) for f in m.polygons)
        allcounts[(rev, o.name)] = counts
        invalid = sum(
            1
            for f in m.polygons
            if f.material_index >= len(m.materials)
            or m.materials[f.material_index] is None
        )
        meshes[o.name] = {
            "faces": len(m.polygons),
            "slots": len(m.materials),
            "invalid_face_materials": invalid,
            "empty_slots": [i for i, x in enumerate(m.materials) if x is None],
        }
        if invalid:
            issues.append(o.name)
    out[rev] = {
        "file": path,
        "sha256": hashlib.sha256(open(path, "rb").read()).hexdigest(),
        "version": bpy.app.version_string,
        "libraries": len(bpy.data.libraries),
        "unpacked_images": [
            i.name for i in bpy.data.images if i.source == "FILE" and not i.packed_file
        ],
        "collections": [
            c.name
            for c in bpy.data.collections
            if "massing_windsor_halls_80aeb51" in c.name
        ],
        "meshes": meshes,
        "bad_material_meshes": issues,
    }
for name in sorted(
    set(n for r, n in allcounts if r == "r04")
    | set(n for r, n in allcounts if r == "r06")
):
    a = allcounts.get(("r04", name), collections.Counter())
    b = allcounts.get(("r06", name), collections.Counter())
    out.setdefault("diff_r04_r06", {})[name] = {
        "removed": sum((a - b).values()),
        "added": sum((b - a).values()),
    }
# Independently regenerate the builder's explicitly designated furniture sections, then compare multisets to the actual removed face multiset.
sys.path.insert(0, str(source_dir))
from windsor_core import MeshBuilder, Frame, add_dining_chair, glass_quad


class Mats(dict):
    def __missing__(self, k):
        self[k] = bpy.data.materials.new("review_tmp_" + k)
        return self[k]


mats = Mats()
mb_fu = MeshBuilder("review_generated")
mb_gl = MeshBuilder("review_generated_glass")
z_f1 = 0.30
z_eave = 7.40
src = (source_dir / "windsor_dining.py").read_text(encoding="utf-8")
section = src.split("    # B. Grand Marketplace Seating Hall", 1)[1].split(
    "    # D. Commercial Kitchen", 1
)[0]
exec(textwrap.dedent(section[section.index("\n") + 1 :]))
m = bpy.data.meshes.new("review_generated")
mb_fu.bm.to_mesh(m)
generated = collections.Counter(key(f, m) for f in m.polygons)
a = allcounts[("r04", "Windsor_Interior_Furniture")]
b = allcounts[("r06", "Windsor_Interior_Furniture")]
removed = a - b
out["component_check"] = {
    "generated_faces": sum(generated.values()),
    "removed_faces": sum(removed.values()),
    "generated_not_removed": sum((generated - removed).values()),
    "removed_not_generated": sum((removed - generated).values()),
    "basis": "B/C builder furniture face multiset, vertex coordinates rounded 0.0001 m; not proof of real-world obsolescence",
}
with open(output, "w") as f:
    json.dump(out, f, indent=2)
print(
    "REVIEW",
    json.dumps(
        {
            "component_check": out["component_check"],
            "diff": out["diff_r04_r06"],
            "bad_material_meshes": {x: out[x]["bad_material_meshes"] for x in paths},
        },
        indent=2,
    ),
)
