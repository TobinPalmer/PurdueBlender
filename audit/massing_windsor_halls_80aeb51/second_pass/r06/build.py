import bpy, bmesh, sys, os, collections, hashlib, json, textwrap
from pathlib import Path

here = Path(__file__).resolve().parent
source_dir = here.parent / "scripts"
baseline, output = (Path(arg).resolve() for arg in sys.argv[sys.argv.index("--") + 1 :])
if output in {Path(bpy.data.filepath).resolve(), baseline}:
    raise ValueError("Use a separate output path for r06.")
sys.path.insert(0, str(source_dir))
from windsor_core import MeshBuilder, Frame, add_dining_chair, glass_quad


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1048576), b""):
            h.update(chunk)
    return h.hexdigest()


for name, digest in {
    "windsor_core.py": "abe51e16977fbd040949d0cbf94b50f90a7254ffe9153a2d2e35e57b41e6f572",
    "windsor_dining.py": "6eb79b4e75cb3b18f21462d8881a4462582a882e0751a8788b72ab6bed650efd",
}.items():
    if sha(source_dir / name) != digest:
        raise ValueError(f"Frozen Windsor builder source required: {name}.")
assert (
    sha(bpy.data.filepath)
    == "f563066547134fbcb063ea8e47458c84499e14c2d784b0a13acd34acfc418176"
)
assert (
    sha(str(baseline))
    == "d62f137c5170d21b3edeb5441a416f079180104f54052661e5e2f8b5e00e4187"
)


class Mats(dict):
    def __missing__(self, k):
        self[k] = bpy.data.materials.get("__temp_" + k) or bpy.data.materials.new(
            "__temp_" + k
        )
        return self[k]


mats = Mats()
mb_fu = MeshBuilder("generated")
mb_gl = MeshBuilder("generated_glass")
z_f1 = 0.30
z_eave = 7.40
src = open(source_dir / "windsor_dining.py").read()
section = src.split("    # B. Grand Marketplace Seating Hall", 1)[1].split(
    "    # D. Commercial Kitchen", 1
)[0]
section = section[section.index("\n") + 1 :]
exec(textwrap.dedent(section))


def key_coords(coords):
    return tuple(sorted(tuple(round(v, 4) for v in p) for p in coords))


def key(f, m):
    return key_coords([m.vertices[i].co for i in f.vertices])


gen = bpy.data.meshes.new("generated")
mb_fu.bm.to_mesh(gen)
mb_fu.bm.free()
mb_gl.bm.free()
counts = collections.Counter(key(f, gen) for f in gen.polygons)
names = ["Windsor_Interior_Walls_Floors", "Windsor_Interior_Furniture"]
orig = {n: bpy.data.objects[n].data for n in names}
with bpy.data.libraries.load(str(baseline), link=False) as (src, dst):
    dst.meshes = [orig[n].name for n in names]
loaded = dict(zip(names, dst.meshes))
mesh = loaded[names[1]]
removed = []
for f in mesh.polygons:
    k = key(f, mesh)
    if counts[k]:
        counts[k] -= 1
        removed.append(f.index)
missing = sum(counts.values())
print(
    "generated",
    len(gen.polygons),
    "matched",
    len(removed),
    "unmatched",
    missing,
    flush=True,
)
if missing:
    raise RuntimeError(
        "Generated component faces do not match exact r04; refusing to save"
    )
bm = bmesh.new()
bm.from_mesh(mesh)
bm.faces.ensure_lookup_table()
bmesh.ops.delete(bm, geom=[bm.faces[i] for i in removed], context="FACES")
bm.to_mesh(mesh)
bm.free()
for n, mesh in loaded.items():
    for i, m in enumerate(mesh.materials):
        if m and m.name.endswith(".001"):
            old = bpy.data.materials.get(m.name[:-4])
            if old:
                mesh.materials[i] = old
    bpy.data.objects[n].data = mesh
# Purge temporary mesh/materials without affecting the asset.
bpy.data.meshes.remove(gen)
for m in list(bpy.data.materials):
    if m.name.startswith("__temp_") and not m.users:
        bpy.data.materials.remove(m)
bpy.ops.wm.save_as_mainfile(filepath=str(output))
with open(output.with_name("build_stats.json"), "w") as f:
    json.dump(
        {
            "generated_faces": len(removed) + missing,
            "matched_faces": len(removed),
            "unmatched": missing,
            "source_sections": "B and C",
            "r04_baseline_faces_remaining": len(mesh.polygons),
        },
        f,
        indent=2,
    )
