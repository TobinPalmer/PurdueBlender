"""Update purdue_campus_master.blend cleanly in Blender 5.3, then fresh-open verify & render.

Modes:
  --mode apply  --spec <json_path>   : Open master, apply Placement_<id> updates and/or unlink
                                       superseded collections, normalize // relative paths, verify
                                       PGSC override & 0 missing libs, and save master.
  --mode verify --spec <json_path>   : Open master FRESH (read-only!), verify 0 missing libs,
                                       PGSC override, exact bounds of target buildings, confirm
                                       unlinked collections are absent, update modular/verification.json,
                                       and render neighborhood check PNGs (`master_fresh_open.png`).
"""
from __future__ import annotations

import argparse
import json
import math
import os
import sys
import time
from datetime import date
from pathlib import Path

import bpy
import numpy as np
from mathutils import Matrix, Vector

t0 = time.time()


def log(msg: str) -> None:
    print(f"[{time.time() - t0:6.1f}s] {msg}", flush=True)


ROOT = Path(__file__).resolve().parents[1]
MODULAR = ROOT / "modular"
MASTER_PATH = ROOT / "purdue_campus_master.blend"
MANIFEST_PATH = MODULAR / "manifest.json"
VERIF_PATH = MODULAR / "verification.json"


def collection_local_matrix(obj: bpy.types.Object, cache: dict) -> Matrix:
    if obj in cache:
        return cache[obj]
    m = obj.matrix_local.copy()
    if obj.parent is not None:
        m = collection_local_matrix(obj.parent, cache) @ m
    cache[obj] = m
    return m


def measure_collection_world_bbox(col: bpy.types.Collection, inst_mat: Matrix) -> list[list[float]] | None:
    cache: dict = {}
    chunks = []
    for o in col.all_objects:
        if o.type not in {"MESH", "CURVE", "FONT"} or o.hide_render:
            continue
        wmat = inst_mat @ collection_local_matrix(o, cache)
        if o.type == "MESH" and o.data is not None and len(o.data.vertices) > 0:
            nv = len(o.data.vertices)
            buf = np.empty(nv * 3, dtype=np.float32)
            o.data.vertices.foreach_get("co", buf)
            pts = buf.reshape((nv, 3))
            m_np = np.array(wmat, dtype=np.float32)
            chunks.append(pts @ m_np[:3, :3].T + m_np[:3, 3])
        else:
            chunks.append(np.array([tuple(wmat @ Vector(c)) for c in o.bound_box], dtype=np.float32))
    if not chunks:
        return None
    all_pts = np.vstack(chunks)
    mins = all_pts.min(axis=0)
    maxs = all_pts.max(axis=0)
    return [
        [round(float(mins[0]), 4), round(float(maxs[0]), 4)],
        [round(float(mins[1]), 4), round(float(maxs[1]), 4)],
        [round(float(mins[2]), 4), round(float(maxs[2]), 4)],
    ]


def find_building_in_master(aid: str, manifest_by_id: dict):
    scene = bpy.context.scene
    marker = bpy.data.objects.get(f"Placement_{aid}")
    if marker is not None and marker.instance_collection is not None:
        return marker.instance_collection, marker.matrix_world.copy(), marker
    rec = manifest_by_id.get(aid)
    if rec:
        col_name = rec["collection"]
        for c in scene.collection.children:
            if c.name == col_name:
                return c, Matrix.Identity(4), None
    return None, None, None


def normalize_libraries() -> tuple[int, list[str]]:
    missing = []
    fixed = 0
    for lib in bpy.data.libraries:
        abs_p = Path(bpy.path.abspath(lib.filepath)).resolve()
        if not abs_p.is_file():
            missing.append(lib.filepath)
            continue
        try:
            rel = os.path.relpath(abs_p, ROOT).replace("\\", "/")
            desired = "//" + rel
            if lib.filepath != desired:
                lib.filepath = desired
                fixed += 1
        except ValueError:
            pass
    return fixed, missing


def do_apply(spec: dict) -> None:
    log("Opening purdue_campus_master.blend for edit...")
    bpy.ops.wm.open_mainfile(filepath=str(MASTER_PATH))
    scene = bpy.context.scene
    root_col = scene.collection
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    by_id = {a["id"]: a for a in manifest["assets"]}

    # 1. Unlink superseded / duplicate collections
    unlinked = []
    for col_name in spec.get("unlink_collections", []):
        for c in list(root_col.children):
            if c.name == col_name:
                root_col.children.unlink(c)
                unlinked.append(col_name)
                log(f"Unlinked collection from master scene: {col_name}")
        # Also remove any Placement_ marker pointing to it
        for obj in list(scene.objects):
            if obj.instance_type == "COLLECTION" and obj.instance_collection and obj.instance_collection.name == col_name:
                bpy.data.objects.remove(obj, do_unlink=True)
                log(f"Removed placement marker for unlinked collection: {obj.name}")

    # 2. Apply Placement_<id> coordinate / rotation updates
    updated_markers = []
    for aid, upd in (spec.get("placement_updates") or {}).items():
        mname = f"Placement_{aid}"
        marker = bpy.data.objects.get(mname)
        if marker is None:
            raise RuntimeError(f"Placement marker not found: {mname}")
        if "xy" in upd:
            x, y = float(upd["xy"][0]), float(upd["xy"][1])
            z = float(upd.get("z", 0.0))
            marker.location = (x, y, z)
            marker["placement_origin_xy_m"] = [x, y]
        if "rot_z_deg" in upd:
            marker.rotation_euler = (0.0, 0.0, math.radians(float(upd["rot_z_deg"])))
        updated_markers.append(mname)
        log(f"Updated {mname}: loc={list(marker.location)}, rot_z_deg={math.degrees(marker.rotation_euler.z):.3f}")

    # 3. Ensure any newly linked 10/10 building is linked if specified
    for aid in spec.get("ensure_linked_ids", []):
        rec = by_id.get(aid)
        if rec is None:
            raise RuntimeError(f"Asset missing from manifest: {aid}")
        col_name = rec["collection"]
        expected = (MODULAR / rec["file"]).resolve()
        col = next((c for c in bpy.data.collections if c.name == col_name), None)
        if col is None:
            with bpy.data.libraries.load(str(expected), link=True, relative=True) as (src, dst):
                if col_name not in src.collections:
                    raise RuntimeError(f"{col_name} missing in {expected}")
                dst.collections = [col_name]
            col = dst.collections[0]
        if rec.get("kind") == "detailed":
            mname = f"Placement_{aid}"
            marker = bpy.data.objects.get(mname)
            if marker is None:
                marker = bpy.data.objects.new(mname, None)
                root_col.objects.link(marker)
            marker.empty_display_type = "PLAIN_AXES"
            marker.empty_display_size = 8.0
            marker.instance_type = "COLLECTION"
            marker.instance_collection = col
            xy = rec["placement_origin_xy_m"]
            marker.location = (xy[0], xy[1], 0.0)
            marker["asset_id"] = aid
            marker["placement_origin_xy_m"] = list(xy)
            marker["linked_library"] = rec["file"]
        else:
            if col not in list(root_col.children):
                root_col.children.link(col)
        log(f"Ensured linked: {aid} ({col_name})")

    # 4. Purge unreferenced orphan libraries/collections cleanly (so unlinked superseded libs don't linger)
    bpy.ops.outliner.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True)

    # 5. Normalize all library paths to portable // relative POSIX paths
    fixed_paths, missing_libs = normalize_libraries()
    log(f"Normalized {fixed_paths} library paths; missing_libs={len(missing_libs)}")
    if missing_libs:
        raise RuntimeError(f"Missing libraries: {missing_libs[:5]}")

    # 6. Verify PGSC override intact
    pgsc = bpy.data.collections.get("MasterOverride_NorthwesternParkingGarage_PGSC")
    pgsc_ok = pgsc is not None and pgsc in list(root_col.children)
    if not pgsc_ok:
        raise RuntimeError("MasterOverride_NorthwesternParkingGarage_PGSC missing!")

    log("Saving purdue_campus_master.blend...")
    bpy.ops.wm.save_as_mainfile(filepath=str(MASTER_PATH))
    log(f"DONE apply: unlinked={unlinked}, updated_markers={updated_markers}, libs={len(bpy.data.libraries)}")


def render_neighborhood_check(aid: str, bbox: list[list[float]], out_png: Path) -> None:
    """Fast Cycles CPU neighborhood check render (hides distant collections >220m away in memory only)."""
    scene = bpy.context.scene
    cx = 0.5 * (bbox[0][0] + bbox[0][1])
    cy = 0.5 * (bbox[1][0] + bbox[1][1])
    cz = 0.5 * (bbox[2][0] + bbox[2][1])
    dx = max(12.0, bbox[0][1] - bbox[0][0])
    dy = max(12.0, bbox[1][1] - bbox[1][0])
    dz = max(6.0, bbox[2][1] - bbox[2][0])
    span = max(dx, dy, dz)

    # Save & adjust visibility for fast local BVH (strictly read-only, never saved!)
    hidden_objs = []
    hidden_cols = []
    radius = max(200.0, span * 2.5)
    for obj in scene.objects:
        if obj.name.startswith("Placement_") and not obj.hide_render:
            dist = math.hypot(obj.location.x - cx, obj.location.y - cy)
            if dist > radius:
                obj.hide_render = True
                hidden_objs.append(obj)
    for col in scene.collection.children:
        if col.name in {"Asset_campus_site", "Linked_Engineering_Mall_Patch", "MasterOverride_NorthwesternParkingGarage_PGSC"}:
            continue
        if col.hide_render:
            continue
        # Quick check first mesh object location/bound_box
        keep = False
        for o in col.all_objects:
            if o.type == "MESH":
                p = o.matrix_world @ Vector(o.bound_box[0])
                if math.hypot(p.x - cx, p.y - cy) <= radius + 120.0:
                    keep = True
                break
        if not keep:
            col.hide_render = True
            hidden_cols.append(col)

    # Create temporary camera at high oblique SW viewpoint showing footprint + neighboring roads/buildings
    cam_data = bpy.data.cameras.new("Temp_Verify_Cam")
    cam_data.lens = 35.0
    cam_data.clip_start = 0.5
    cam_data.clip_end = 5000.0
    cam_obj = bpy.data.objects.new("Temp_Verify_Cam", cam_data)
    scene.collection.objects.link(cam_obj)
    cam_dist = span * 1.45 + 25.0
    cam_pos = Vector((cx - cam_dist * 0.65, cy - cam_dist * 0.72, max(28.0, cz + cam_dist * 0.85)))
    target = Vector((cx, cy, max(2.0, cz * 0.4)))
    cam_obj.location = cam_pos
    cam_obj.rotation_euler = (target - cam_pos).to_track_quat("-Z", "Y").to_euler()
    scene.camera = cam_obj

    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = 16
    scene.cycles.use_denoising = False
    scene.cycles.max_bounces = 2
    scene.cycles.diffuse_bounces = 1
    scene.cycles.glossy_bounces = 1
    scene.render.resolution_x = 960
    scene.render.resolution_y = 640
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    out_png.parent.mkdir(parents=True, exist_ok=True)
    scene.render.filepath = str(out_png)
    log(f"Rendering fresh-open neighborhood check for {aid} -> {out_png.name}...")
    bpy.ops.render.render(write_still=True)

    # Restore visibility & clean up temp camera
    bpy.data.objects.remove(cam_obj, do_unlink=True)
    bpy.data.cameras.remove(cam_data, do_unlink=True)
    for o in hidden_objs:
        o.hide_render = False
    for c in hidden_cols:
        c.hide_render = False


def do_verify(spec: dict) -> None:
    log("Opening purdue_campus_master.blend FRESH (read-only)...")
    bpy.ops.wm.open_mainfile(filepath=str(MASTER_PATH))
    scene = bpy.context.scene
    root_col = scene.collection
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    by_id = {a["id"]: a for a in manifest["assets"]}

    errors = []
    missing_libs = []
    for lib in bpy.data.libraries:
        if not Path(bpy.path.abspath(lib.filepath)).is_file():
            missing_libs.append(lib.filepath)
    if missing_libs:
        errors.append(f"Missing libraries: {missing_libs[:5]}")

    pgsc = bpy.data.collections.get("MasterOverride_NorthwesternParkingGarage_PGSC")
    pgsc_ok = pgsc is not None and pgsc in list(root_col.children)
    if not pgsc_ok:
        errors.append("PGSC override missing")

    # Confirm unlinked collections are truly absent from root scene
    root_child_names = {c.name for c in root_col.children}
    for col_name in spec.get("unlink_collections", []):
        if col_name in root_child_names:
            errors.append(f"Collection still linked in master: {col_name}")

    # Verify target buildings
    checked = {}
    for aid in spec.get("verify_ids", []):
        col, inst_mat, marker = find_building_in_master(aid, by_id)
        if col is None:
            errors.append(f"Target building not linked in master: {aid}")
            continue
        bbox = measure_collection_world_bbox(col, inst_mat)
        if bbox is None:
            errors.append(f"Target building has zero geometry in master: {aid}")
            continue
        checked[aid] = {
            "collection": col.name,
            "library_filepath": col.library.filepath if col.library else None,
            "marker_loc": [round(float(v), 4) for v in marker.location] if marker else None,
            "world_bbox_m": bbox,
        }
        log(f"  Verified {aid}: bbox={bbox} lib={checked[aid]['library_filepath']}")

    # Render requested fresh-open neighborhood PNGs
    for aid in spec.get("render_ids", []):
        if aid in checked:
            out_png = ROOT / "audit" / "alignment_10_of_10" / aid / "master_fresh_open.png"
            render_neighborhood_check(aid, checked[aid]["world_bbox_m"], out_png)

    # Update modular/verification.json cleanly
    detailed = [a for a in manifest["assets"] if a.get("kind") == "detailed"]
    fin_dir = ROOT / "finished_buildings"
    fin_count = sum(1 for d in fin_dir.iterdir() if d.is_dir()) if fin_dir.is_dir() else 0
    verif = {
        "status": "PASS" if not errors else "FAIL",
        "date": date.today().isoformat(),
        "blender_version": bpy.app.version_string,
        "asset_count": len(manifest["assets"]),
        "building_count": sum(a.get("kind") != "site" for a in manifest["assets"]),
        "detailed_asset_count": len(detailed),
        "master_placement_markers": sum(1 for o in scene.objects if o.name.startswith("Placement_")),
        "library_count": len(bpy.data.libraries),
        "missing_library_count": len(missing_libs),
        "verified_10_of_10_integrated_count": fin_count,
        "pgsc_garage_master_override": {
            "collection": "MasterOverride_NorthwesternParkingGarage_PGSC" if pgsc_ok else None,
            "status": "PASS" if pgsc_ok else "MISSING",
        },
        "errors": errors,
    }
    VERIF_PATH.write_text(json.dumps(verif, indent=2), encoding="utf-8")

    out_report = spec.get("verify_report_path")
    if out_report:
        Path(out_report).write_text(
            json.dumps({"verification": verif, "checked": checked}, indent=2),
            encoding="utf-8",
        )
    print(json.dumps({"verification": verif, "checked": checked}, indent=2), flush=True)
    if errors:
        raise RuntimeError("Fresh-open verification failed: " + "; ".join(errors))


def main() -> None:
    argv = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", choices=["apply", "verify"], required=True)
    ap.add_argument("--spec", required=True)
    args = ap.parse_args(argv)
    spec = json.loads(Path(args.spec).read_text(encoding="utf-8"))
    if args.mode == "apply":
        do_apply(spec)
    else:
        do_verify(spec)


if __name__ == "__main__":
    main()
