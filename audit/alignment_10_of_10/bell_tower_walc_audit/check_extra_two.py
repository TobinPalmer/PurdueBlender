"""Quick read-only Blender 5.3 check for massing_house_301841254_29ab02d (FID 793)
and massing_veterinary_pathology_building_48b5a5b (FID 220) in purdue_campus_master.blend.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import bpy
import numpy as np
from mathutils import Matrix, Vector

ROOT = Path(__file__).resolve().parents[3]
OUT_DIR = Path(__file__).resolve().parent
MANIFEST = json.loads((ROOT / "modular" / "manifest.json").read_text(encoding="utf-8"))
GIS = json.loads((ROOT / "research" / "second_pass" / "shared" / "official_purdue_buildings_wgs84_snapshot.json").read_text(encoding="utf-8"))

LAT0, LON0 = 40.4274, -86.9137


def ll_to_xy(lat: float, lon: float) -> tuple[float, float]:
    return (
        (lon - LON0) * 111412.84 * math.cos(math.radians(LAT0)),
        (lat - LAT0) * 111040.0,
    )


def col_local_mat(obj, cache):
    if obj in cache:
        return cache[obj]
    m = obj.matrix_local.copy()
    if obj.parent is not None:
        m = col_local_mat(obj.parent, cache) @ m
    cache[obj] = m
    return m


def get_verts(col, imat):
    cache = {}
    chunks = []
    for o in col.all_objects:
        if o.type != "MESH" or o.data is None or o.hide_render:
            continue
        nv = len(o.data.vertices)
        if nv == 0:
            continue
        wm = imat @ col_local_mat(o, cache)
        buf = np.empty(nv * 3, dtype=np.float32)
        o.data.vertices.foreach_get("co", buf)
        pts = buf.reshape((nv, 3))
        m_np = np.array(wm, dtype=np.float32)
        chunks.append(pts @ m_np[:3, :3].T + m_np[:3, 3])
    return np.vstack(chunks) if chunks else np.zeros((0, 3), dtype=np.float32)


def main() -> None:
    scene = bpy.context.scene
    root_col = scene.collection
    by_id = {a["id"]: a for a in MANIFEST["assets"]}
    gis_by_fid = {}
    for f in GIS["features"]:
        fid = f["attributes"].get("FID")
        rings = (f.get("geometry") or {}).get("rings") or []
        if rings:
            pts = [ll_to_xy(lat, lon) for r in rings for lon, lat in r]
            gis_by_fid[fid] = {
                "name": f["attributes"].get("BUILDING_N"),
                "abbr": f["attributes"].get("BLDG_ABBR"),
                "bbox_xy": [[round(min(p[0] for p in pts), 4), round(max(p[0] for p in pts), 4)],
                            [round(min(p[1] for p in pts), 4), round(max(p[1] for p in pts), 4)]],
                "ctr_xy": [round(0.5 * (min(p[0] for p in pts) + max(p[0] for p in pts)), 4),
                           round(0.5 * (min(p[1] for p in pts) + max(p[1] for p in pts)), 4)],
            }

    targets = [
        ("massing_house_301841254_29ab02d", 793),
        ("massing_veterinary_pathology_building_48b5a5b", 220),
    ]
    out = {}
    for bid, fid in targets:
        mrec = by_id.get(bid, {})
        col_name = mrec.get("collection", f"Asset_{bid}")
        marker = bpy.data.objects.get(f"Placement_{bid}")
        root_col_match = [c for c in root_col.children if c.name == col_name]
        instances = [o for o in scene.objects if o.instance_type == "COLLECTION" and o.instance_collection and o.instance_collection.name == col_name]

        placements_info = []
        for inst in instances:
            pts = get_verts(inst.instance_collection, inst.matrix_world)
            w_mask = (pts[:, 2] >= 0.5) & (pts[:, 2] <= 4.0)
            wpts = pts[w_mask] if np.count_nonzero(w_mask) >= 3 else pts
            placements_info.append({
                "link_type": "instance",
                "obj_name": inst.name,
                "loc": [round(float(v), 4) for v in inst.location],
                "rot_deg": [round(math.degrees(float(v)), 3) for v in inst.rotation_euler],
                "world_bbox": [[round(float(pts[:, i].min()), 4), round(float(pts[:, i].max()), 4)] for i in range(3)],
                "wall_bbox_xy": [[round(float(wpts[:, i].min()), 4), round(float(wpts[:, i].max()), 4)] for i in range(2)],
                "wall_ctr_xy": [round(0.5 * float(wpts[:, 0].min() + wpts[:, 0].max()), 4),
                                round(0.5 * float(wpts[:, 1].min() + wpts[:, 1].max()), 4)],
                "dist_to_origin_m": round(math.hypot(0.5 * float(wpts[:, 0].min() + wpts[:, 0].max()),
                                                     0.5 * float(wpts[:, 1].min() + wpts[:, 1].max())), 2),
            })
        for c in root_col_match:
            pts = get_verts(c, Matrix.Identity(4))
            w_mask = (pts[:, 2] >= 0.5) & (pts[:, 2] <= 4.0)
            wpts = pts[w_mask] if np.count_nonzero(w_mask) >= 3 else pts
            placements_info.append({
                "link_type": "direct_root_collection",
                "col_name": c.name,
                "world_bbox": [[round(float(pts[:, i].min()), 4), round(float(pts[:, i].max()), 4)] for i in range(3)],
                "wall_bbox_xy": [[round(float(wpts[:, i].min()), 4), round(float(wpts[:, i].max()), 4)] for i in range(2)],
                "wall_ctr_xy": [round(0.5 * float(wpts[:, 0].min() + wpts[:, 0].max()), 4),
                                round(0.5 * float(wpts[:, 1].min() + wpts[:, 1].max()), 4)],
                "dist_to_origin_m": round(math.hypot(0.5 * float(wpts[:, 0].min() + wpts[:, 0].max()),
                                                     0.5 * float(wpts[:, 1].min() + wpts[:, 1].max())), 2),
            })

        g = gis_by_fid.get(fid)
        for p in placements_info:
            if g:
                dx = round(g["ctr_xy"][0] - p["wall_ctr_xy"][0], 4)
                dy = round(g["ctr_xy"][1] - p["wall_ctr_xy"][1], 4)
                p["gis_dx_dy_err_m"] = [dx, dy, round(math.hypot(dx, dy), 4)]
        out[bid] = {
            "manifest_kind": mrec.get("kind"),
            "manifest_xy": mrec.get("placement_origin_xy_m"),
            "manifest_bounds_world_m": mrec.get("bounds_world_m"),
            "gis_fid": fid,
            "gis": g,
            "master_links_count": len(placements_info),
            "master_links": placements_info,
        }

    (OUT_DIR / "extra_two_check.json").write_text(json.dumps(out, indent=2), encoding="utf-8")
    print(json.dumps(out, indent=2), flush=True)


if __name__ == "__main__":
    main()
