#!/usr/bin/env python3
"""Inspect manifest.json & existing Pete Dye Clubhouse .blend footprint/bounds."""
import json
from pathlib import Path

ROOT = Path("/mnt/c/Users/Tobin/Documents/Blender/PurdueMap")
BID = "massing_the_pete_dye_clubhouse_a3a9641"
m = json.loads((ROOT / "modular/manifest.json").read_text())

def find_entry(obj):
    if isinstance(obj, dict):
        if obj.get("id") == BID:
            return obj
        for v in obj.values():
            r = find_entry(v)
            if r is not None:
                return r
    elif isinstance(obj, list):
        for it in obj:
            r = find_entry(it)
            if r is not None:
                return r
    return None

entry = find_entry(m)
print("=== MANIFEST ENTRY ===")
print(json.dumps(entry, indent=2))
blend_path = ROOT / "modular/buildings" / f"{BID}.blend"
print(f"BLEND EXISTS: {blend_path.exists()} ({blend_path.stat().st_size if blend_path.exists() else 0} bytes)")
audit_dir = ROOT / "audit" / BID
print(f"AUDIT DIR EXISTS: {audit_dir.exists()}")
if audit_dir.exists():
    for p in sorted(audit_dir.rglob("*")):
        print("  ", p.relative_to(audit_dir))
