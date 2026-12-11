import bpy
import hashlib
import json
import sys
from pathlib import Path
from mathutils import Matrix, Vector

work = Path(__file__).parent
root = work.parents[1]
previous = work.parent / "master_10of10_20261211"
graded = "--graded" in sys.argv
corrected = "--corrected" in sys.argv or graded
rows = json.loads((previous / ("corrected-roster.json" if corrected else "approved.json")).read_text())
merged = {m["rank"]: m for m in json.loads((previous / ("corrected-merged.json" if corrected else "merged.json")).read_text())}
scene = bpy.context.scene

def libpath(collection):
    if collection.library:
        lib = collection.library
        return Path(bpy.path.abspath(lib.filepath, library=lib.parent)).resolve()

direct = {}
markers = {}
for coll in scene.collection.children_recursive:
    direct.setdefault((libpath(coll), coll.name), []).append(coll)
for obj in scene.objects:
    coll = obj.instance_collection
    if coll:
        markers.setdefault((libpath(coll), coll.name), []).append(obj)

missing = [lib.filepath for lib in bpy.data.libraries if lib.is_missing or
           not (Path(bpy.path.abspath(lib.filepath)).is_file() or
                Path(bpy.path.abspath(lib.filepath, library=lib.parent)).is_file())]
errors = [f"Missing library {item}" for item in missing]
before = json.loads((previous / "inventory.json").read_text())
original_site_roots = {r[0] for r in before["roots"] if r[0].startswith(("Site_", "MasterOverride_"))}
after_site_roots = {c.name for c in scene.collection.children}
if not original_site_roots <= after_site_roots:
    errors.append(f"Missing preexisting site/override roots: {original_site_roots - after_site_roots}")
if corrected:
    for old_name in ("Asset_massing_house_970455222_90fa014", "Asset_massing_house_117396597_757136b",
                     "Asset_massing_house_117396616_13da063"):
        if any(c.name == old_name for c in scene.collection.children_recursive):
            errors.append(f"Retired duplicate is still active: {old_name}")
report = {}
if graded:
    terrain = scene.objects.get("SiteModule_terrain_campus_wabash")
    if terrain is None or terrain.instance_collection.objects.get("Campus_Terrain_Subgrade_Graded") is None:
        errors.append("Daniel Turf Center graded subgrade is missing")
for row in rows:
    rank = row["rank"]
    record = row["record"]
    f = (root / "modular" / record["file"]).resolve()
    key = f, record["collection"]
    linked = direct.get(key, [])
    if rank == 200:
        candidate=bpy.data.collections["MasterOverride_Alpha_Phi_Upper_Height"]
        assert candidate in scene.collection.children_recursive[:]
        assert candidate.get("approved_source_sha256")==row["approved_sha256"]
        assert sum(obj.type=="MESH" for obj in candidate.all_objects)==16
        assert not linked
        linked=[candidate]
    empties = markers.get(key, [])
    if len(linked) + len(empties) != 1:
        errors.append(f"{rank}: expected one active collection, got {len(linked)} direct and {len(empties)} instanced")
        continue
    c = linked[0] if linked else empties[0].instance_collection
    if c.is_missing or not c.all_objects:
        errors.append(f"{rank}: geometry missing")
        continue
    if rank not in merged:
        continue
    marker = empties[0] if empties else None
    instance = marker.matrix_world @ Matrix.Translation(-c.instance_offset) if marker else Matrix.Identity(4)
    if record["kind"] == "detailed":
        expected = Matrix.Translation(Vector((*record["placement_origin_xy_m"], record.get("placement_origin_z_m", 0.0))))
        if marker is None or max(abs(instance[i][j]-expected[i][j]) for i in range(4) for j in range(4)) > 0.001:
            errors.append(f"{rank}: collection instance does not match manifest translation")
    elif marker and rank == 200:
        expected = Matrix.Diagonal((1, 1, 11.8 / 13.6, 1))
        if max(abs(instance[i][j]-expected[i][j]) for i in range(4) for j in range(4)) > 0.001:
            errors.append("200: candidate instance does not match height-only correction")
    elif marker:
        errors.append(f"{rank}: world-space asset was instanced")
    if marker and (marker.hide_render or not marker.visible_get()):
        errors.append(f"{rank}: placement object hidden")
    if c.hide_render or c.hide_viewport:
        errors.append(f"{rank}: linked collection hidden")
    with f.open("rb") as source:
        digest = hashlib.file_digest(source, "sha256").hexdigest()
    if digest != row["approved_sha256"]:
        errors.append(f"{rank}: SHA-256 does not match approved library")

    points = []
    parts = []
    for obj in c.all_objects:
        if obj.type not in {"MESH", "CURVE", "FONT", "SURFACE"}:
            continue
        m = instance @ obj.matrix_world
        corners = [m @ Vector(p) for p in obj.bound_box]
        bounds = [[round(min(p[i] for p in corners),4), round(max(p[i] for p in corners),4)] for i in range(3)]
        parts.append((obj.name, bounds))
        points.extend(corners)
    if not points:
        errors.append(f"{rank}: no geometry bounds")
        continue
    actual = [[round(min(p[i] for p in points),4), round(max(p[i] for p in points),4)] for i in range(3)]
    report[rank] = dict(id=record["id"], name=row["name"], collection=c.name,
                        library=c.library.filepath if c.library else c["approved_source_file"], sha256=digest, meshes=len(parts),
                        expected_bounds=record.get("bounds_world_m"), actual_bounds=actual,
                        placement=marker.name if marker else None, transform=[list(v) for v in instance],
                        geometry_parts=parts)
    print(f"{rank:3d} {row['name']}: {actual}", flush=True)

path = Path(bpy.data.filepath)
with path.open("rb") as master:
    master_sha = hashlib.file_digest(master, "sha256").hexdigest()
output = dict(status="PASS" if not errors else "FAIL", master_sha256=master_sha, library_count=len(bpy.data.libraries),
              approved_count=len(rows), changed_count=len(merged), scene_objects=len(scene.objects),
              placement_markers=sum(o.name.startswith("Placement_") for o in scene.objects),
              preserved_site_roots=sorted(original_site_roots & after_site_roots),
              missing_libraries=missing, errors=errors, buildings=report)
(work / "alpha-phi-upper-verified.json").write_text(json.dumps(output, indent=2), encoding="utf-8")
print({k:v for k,v in output.items() if k!="buildings"}, flush=True)
if errors:
    raise RuntimeError(errors)
