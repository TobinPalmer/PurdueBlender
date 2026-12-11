"""Fast, instrumented sync & verification of purdue_campus_master.blend for all verified 10/10 buildings."""
import bpy
import hashlib
import json
import os
import time
from datetime import date
from pathlib import Path
from mathutils import Vector

t0 = time.time()
def log(msg):
    print(f"[{time.time()-t0:6.1f}s] {msg}", flush=True)

ROOT = Path(__file__).resolve().parents[1]
MODULAR = ROOT / "modular"
manifest_path = MODULAR / "manifest.json"
manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
scene = bpy.context.scene
root_collection = scene.collection
asset_by_id = {a["id"]: a for a in manifest["assets"]}
detailed = [a for a in manifest["assets"] if a.get("kind") == "detailed"]
excluded_ids = {r["id"] for r in manifest.get("excluded_assets", [])}

log(f"Loaded master: scene={scene.name}, libraries={len(bpy.data.libraries)}, objects={len(scene.objects)}")

def resolve_library(collection):
    if collection is None or collection.library is None:
        return None
    return Path(bpy.path.abspath(collection.library.filepath)).resolve()

def ensure_linked_collection(record):
    expected = (MODULAR / record["file"]).resolve()
    col_name = record["collection"]
    # Search all collections with matching name & library
    for c in bpy.data.collections:
        if c.name == col_name and resolve_library(c) == expected:
            return c
    log(f"  Linking missing collection {col_name} from {record['file']}")
    with bpy.data.libraries.load(str(expected), link=True, relative=True) as (src, dst):
        if col_name not in src.collections:
            raise RuntimeError(f"{col_name} missing from {expected}")
        dst.collections = [col_name]
    col = dst.collections[0]
    if col is None:
        raise RuntimeError(f"Failed to link {col_name}")
    return col

def collection_local_matrix(obj, cache):
    if obj in cache:
        return cache[obj]
    m = obj.matrix_local.copy()
    if obj.parent is not None:
        m = collection_local_matrix(obj.parent, cache) @ m
    cache[obj] = m
    return m

def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()

# 1. Verify all 110 detailed Placement_<id> markers
log(f"Verifying {len(detailed)} detailed placement markers...")
expected_marker_names = {f"Placement_{a['id']}" for a in detailed}
removed_stale = []
for obj in list(scene.objects):
    if obj.name.startswith("Placement_") and obj.name not in expected_marker_names:
        removed_stale.append(obj.name)
        bpy.data.objects.remove(obj, do_unlink=True)

for record in detailed:
    col = ensure_linked_collection(record)
    if col in list(root_collection.children):
        root_collection.children.unlink(col)
    mname = f"Placement_{record['id']}"
    marker = bpy.data.objects.get(mname)
    if marker is None:
        marker = bpy.data.objects.new(mname, None)
        root_collection.objects.link(marker)
    marker.empty_display_type = "PLAIN_AXES"
    marker.empty_display_size = 8.0
    marker.instance_type = "COLLECTION"
    marker.instance_collection = col
    xy = record["placement_origin_xy_m"]
    marker.location = (xy[0], xy[1], record.get("placement_origin_z_m", 0.0))
    marker.rotation_euler = (0.0, 0.0, 0.0)
    marker.scale = (1.0, 1.0, 1.0)
    marker["asset_id"] = record["id"]
    marker["placement_origin_xy_m"] = list(xy)
    marker["linked_library"] = record["file"]

# 2. Verify all 33 verified 10/10 buildings specifically (detailed AND massing)
fin_dir = ROOT / "finished_buildings"
fin_ids = sorted(d.name for d in fin_dir.iterdir() if d.is_dir())
log(f"Auditing all {len(fin_ids)} verified 10/10 buildings in master...")
synced_records = []
errors = []

for bid in fin_ids:
    rec = asset_by_id.get(bid)
    if rec is None:
        errors.append(f"10/10 building missing from manifest: {bid}")
        continue
    col = ensure_linked_collection(rec)
    kind = rec.get("kind")
    if kind == "massing":
        if col not in list(root_collection.children):
            root_collection.children.link(col)
    elif kind == "detailed":
        if col in list(root_collection.children):
            root_collection.children.unlink(col)
        marker = bpy.data.objects.get(f"Placement_{bid}")
        if marker is None or marker.instance_collection != col:
            errors.append(f"10/10 detailed marker mismatch: {bid}")

    objs = list(col.all_objects)
    mesh_objs = [o for o in objs if o.type in {"MESH", "CURVE", "FONT"}]
    cache = {}
    pts = [collection_local_matrix(o, cache) @ Vector(c) for o in mesh_objs for c in o.bound_box]
    if not pts:
        errors.append(f"10/10 building has zero geometry: {bid}")
        continue
    local = [[min(p[i] for p in pts), max(p[i] for p in pts)] for i in range(3)]
    if kind == "detailed":
        xy = rec["placement_origin_xy_m"]
        offset = (*xy, rec.get("placement_origin_z_m", 0.0))
        world = [[v + offset[i] for v in local[i]] for i in range(3)]
        rec["local_bounds_m"] = local
        rec["bounds_world_m"] = world
    else:
        world = local
        rec["bounds_world_m"] = world

    actual_names = [o.name for o in objs]
    if sorted(rec.get("objects", [])) != sorted(actual_names):
        rec["objects"] = actual_names
    rec["object_count"] = len(objs)

    src_path = (MODULAR / rec["file"]).resolve()
    synced_records.append({
        "building_id": bid,
        "kind": kind,
        "collection": col.name,
        "library_filepath": col.library.filepath if col.library else None,
        "asset_sha256": sha256_file(src_path),
        "object_count": len(objs),
        "mesh_count": len(mesh_objs),
        "placement_origin_xy_m": rec.get("placement_origin_xy_m"),
        "bounds_world_m": world,
    })

# 3. Also refresh counts/bounds for all other detailed assets whose membership changed
log("Refreshing detailed manifest counts/bounds...")
for rec in detailed:
    if rec["id"] in fin_ids:
        continue
    col = bpy.data.collections.get(rec["collection"])
    if col is None:
        continue
    objs = list(col.all_objects)
    actual_names = [o.name for o in objs]
    if sorted(rec.get("objects", [])) != sorted(actual_names):
        rec["objects"] = actual_names
    rec["object_count"] = len(objs)

# 4. Normalize all library filepaths to portable //relative paths (POSIX slashes)
log("Normalizing library paths to portable relative paths...")
missing_libs = []
fixed_paths = 0
for lib in bpy.data.libraries:
    abs_p = Path(bpy.path.abspath(lib.filepath)).resolve()
    if not abs_p.is_file():
        missing_libs.append(lib.filepath)
        continue
    try:
        rel = os.path.relpath(abs_p, ROOT).replace("\\", "/")
        desired = "//" + rel
        if lib.filepath != desired:
            lib.filepath = desired
            fixed_paths += 1
    except ValueError:
        pass
log(f"Normalized {fixed_paths} library paths; missing={len(missing_libs)}")
if missing_libs:
    errors.append(f"Missing libraries: {missing_libs[:5]}")

# 5. Check PGSC garage override preserved
pgsc_override = bpy.data.collections.get("MasterOverride_NorthwesternParkingGarage_PGSC")
pgsc_ok = pgsc_override is not None and pgsc_override in list(root_collection.children)
log(f"PGSC override intact: {pgsc_ok}")

# 6. Write updated manifest + verification + audit record
manifest["detailed_asset_count"] = len(detailed)
manifest["last_master_build"] = date.today().isoformat()
manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")

verification = {
    "status": "PASS" if not errors else "FAIL",
    "date": date.today().isoformat(),
    "blender_version": bpy.app.version_string,
    "asset_count": len(manifest["assets"]),
    "building_count": sum(a.get("kind") != "site" for a in manifest["assets"]),
    "detailed_asset_count": len(detailed),
    "master_placement_markers": sum(1 for o in scene.objects if o.name.startswith("Placement_")),
    "removed_stale_placement_markers": removed_stale,
    "library_count": len(bpy.data.libraries),
    "missing_library_count": len(missing_libs),
    "normalized_library_paths": fixed_paths,
    "verified_10_of_10_integrated_count": len(synced_records),
    "pgsc_garage_master_override": {
        "collection": "MasterOverride_NorthwesternParkingGarage_PGSC" if pgsc_ok else None,
        "status": "PASS" if pgsc_ok else "MISSING",
    },
    "errors": errors,
}
(MODULAR / "verification.json").write_text(json.dumps(verification, indent=2), encoding="utf-8")

audit_report = dict(verification)
audit_report["buildings_10_of_10"] = synced_records
(ROOT / "audit" / "master_sync_10_of_10_2026-12-07.json").write_text(json.dumps(audit_report, indent=2), encoding="utf-8")

if errors:
    raise RuntimeError("Master sync errors: " + "; ".join(errors))

log("Saving purdue_campus_master.blend...")
bpy.ops.wm.save_as_mainfile(filepath=str(ROOT / "purdue_campus_master.blend"))
log("DONE! Saved purdue_campus_master.blend cleanly.")
print(json.dumps(verification, indent=2), flush=True)
