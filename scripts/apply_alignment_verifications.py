#!/usr/bin/env python3
"""Apply independently verified PASS records from audit/alignment_10_of_10/<bid>/verification.json
to README.md (Section 2 alignment table) and modular/manifest.json (refreshing stale bounds/metadata),
then run scripts/update_readme_10_of_10.py.

Usage:
  python3 scripts/apply_alignment_verifications.py <bid1> <bid2> ...
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
README_PATH = ROOT / "README.md"
MANIFEST_PATH = ROOT / "modular" / "manifest.json"
AUDIT_DIR = ROOT / "audit" / "alignment_10_of_10"

FILE_STEM_TO_ID = {
    "physics_building_phys_3bf42f3": "physics_building",
}


def sanitize_note(note: str) -> str:
    s = " ".join(note.replace("|", "/").splitlines()).strip()
    return s


def extract_bounds_from_verification(v: dict) -> tuple[list[list[float]] | None, list[list[float]] | None]:
    """Return (world_bounds_3x2, local_bounds_3x2) if present in findings.independent_blender_check."""
    f = v.get("findings") or {}
    ibc = f.get("independent_blender_check") or {}
    world = None
    local = None

    wx = ibc.get("master_eval_world_bounds_x") or ibc.get("standalone_world_bounds_x")
    wy = ibc.get("master_eval_world_bounds_y") or ibc.get("standalone_world_bounds_y")
    wz = ibc.get("master_eval_world_bounds_z") or ibc.get("standalone_bounds_z")
    if wx and wy and wz:
        world = [
            [round(float(wx[0]), 4), round(float(wx[1]), 4)],
            [round(float(wy[0]), 4), round(float(wy[1]), 4)],
            [round(float(wz[0]), 4), round(float(wz[1]), 4)],
        ]

    lx = ibc.get("standalone_local_bounds_x")
    ly = ibc.get("standalone_local_bounds_y")
    lz = ibc.get("standalone_bounds_z")
    if lx and ly and lz:
        local = [
            [round(float(lx[0]), 4), round(float(lx[1]), 4)],
            [round(float(ly[0]), 4), round(float(ly[1]), 4)],
            [round(float(lz[0]), 4), round(float(lz[1]), 4)],
        ]
    return world, local


def main() -> None:
    bids = sys.argv[1:]
    if not bids:
        raise SystemExit("Pass one or more building_ids to apply.")

    snapshot_by_id: dict[str, dict] = {}
    snap_path = AUDIT_DIR / "master_snapshot.json"
    if snap_path.is_file():
        snap = json.loads(snap_path.read_text(encoding="utf-8"))
        for b in snap.get("buildings", []):
            snapshot_by_id[b["building_id"]] = b
            if b.get("readme_building_id"):
                snapshot_by_id[b["readme_building_id"]] = b

    verifications: dict[str, dict] = {}
    for bid in bids:
        vp = AUDIT_DIR / bid / "verification.json"
        if not vp.is_file():
            raise RuntimeError(f"Missing verification file: {vp}")
        v = json.loads(vp.read_text(encoding="utf-8"))
        if not v.get("passed"):
            raise RuntimeError(f"Verification did NOT pass for {bid}: {vp}")
        verifications[bid] = v

    # 1. Update modular/manifest.json stale bounds / metadata
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    by_id = {a["id"]: a for a in manifest["assets"]}
    manifest_updates: list[str] = []

    for bid, v in verifications.items():
        rec = by_id.get(bid)
        if rec is None:
            continue
        world_b, local_b = extract_bounds_from_verification(v)
        snap_b = snapshot_by_id.get(bid)
        if world_b is None and snap_b and snap_b.get("world_bbox_m"):
            world_b = snap_b["world_bbox_m"]

        changed = False
        if world_b is not None and rec.get("bounds_world_m") != world_b:
            rec["bounds_world_m"] = world_b
            changed = True
        if rec.get("kind") == "detailed" and local_b is not None and rec.get("local_bounds_m") != local_b:
            rec["local_bounds_m"] = local_b
            changed = True

        # Clean up stale master_visibility on active detailed assets (e.g. Wang Hall)
        if rec.get("kind") == "detailed" and (rec.get("master_visibility") or "").startswith("superseded"):
            rec.pop("master_visibility", None)
            changed = True

        if changed:
            manifest_updates.append(bid)

    if manifest_updates:
        MANIFEST_PATH.write_text(json.dumps(manifest, indent=2), encoding="utf-8")

    # 2. Update README.md Section 2 alignment table
    text = README_PATH.read_text(encoding="utf-8")
    m = re.search(
        r"(<!-- alignment-table:start -->\s*)(.*?)(\s*<!-- alignment-table:end -->)",
        text,
        re.S,
    )
    if not m:
        raise RuntimeError("Could not find alignment-table markers in README.md")

    lines = m.group(2).splitlines()
    new_lines: list[str] = []
    updated_readme: list[str] = []

    for line in lines:
        if not line.startswith("|"):
            new_lines.append(line)
            continue
        parts = [p.strip() for p in line.strip("|").split("|")]
        if len(parts) < 6 or not parts[0].isdigit():
            new_lines.append(line)
            continue

        bm = re.search(r"modular/buildings/([^)`]+)\.blend", parts[1])
        stem = bm.group(1) if bm else None
        bid = FILE_STEM_TO_ID.get(stem, stem) if stem else None

        if bid and bid in verifications:
            v = verifications[bid]
            placement_cell = parts[3]
            if v.get("proposed_manifest_xy"):
                px, py = v["proposed_manifest_xy"]
                placement_cell = f"local (`{px:.1f}, {py:.1f}`)"
            notes = sanitize_note(v.get("readme_notes") or "Verified aligned in master.")
            new_lines.append(
                f"| {parts[0]} | {parts[1]} | {parts[2]} | {placement_cell} | Verified | {notes} |"
            )
            updated_readme.append(bid)
        else:
            new_lines.append(line)

    missing_from_readme = sorted(set(verifications.keys()) - set(updated_readme))
    if missing_from_readme:
        raise RuntimeError(f"Buildings not found in README alignment table: {missing_from_readme}")

    new_text = text[: m.start(2)] + "\n".join(new_lines) + text[m.end(2) :]
    README_PATH.write_text(new_text, encoding="utf-8")

    # 3. Refresh README summary counts
    res = subprocess.run(
        [sys.executable, str(ROOT / "scripts" / "update_readme_10_of_10.py")],
        check=True,
        capture_output=True,
        text=True,
    )
    print("Updated README alignment rows:", len(updated_readme), updated_readme)
    print("Updated manifest.json bounds/metadata:", len(manifest_updates), manifest_updates)
    print(res.stdout.strip())


if __name__ == "__main__":
    main()
