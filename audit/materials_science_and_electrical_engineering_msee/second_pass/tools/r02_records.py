"""Write r02 render_meta.json, status.json and pending_shell.md (plain Python, no Blender).

Run records come from the cache chain logs (chain1 = build + views A + fresh-open, chain2 = official set,
chain3*.log = views B); the asset SHA is checked against r02/builder_log.json.
Usage: python r02_records.py ["blocker text" ...]
"""
import hashlib
import json
import re
import sys
import time
from pathlib import Path

ID = "materials_science_and_electrical_engineering_msee"
SP = Path(__file__).resolve().parent.parent
WC = SP.parents[2]
CACHE = WC.parent / "cache" / ID
REL = "audit/%s/second_pass" % ID
R = SP / "r02"
ASSET = WC / "modular" / "buildings" / (ID + ".blend")
OFFICIAL = ["north", "south", "east", "west", "northeast", "northwest", "southeast", "southwest",
            "roof", "eye_south", "eye_north", "eye_east", "eye_west"]
now = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as fh:
        for b in iter(lambda: fh.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def runs(name):
    """Every 'run_blender: exit RC after Ns; full log: PATH' line of a cache chain log."""
    out = []
    for p in sorted((CACHE / "r02").glob(name)):
        txt = p.read_text(encoding="utf-8", errors="replace")
        for m in re.finditer(r"run_blender: exit (\S+) after (\d+)s; full log: (\S+)", txt):
            out.append({"chain_log": "cache/%s/r02/%s" % (ID, p.name), "rc": m.group(1),
                        "seconds": int(m.group(2)), "log": m.group(3).replace("\\", "/")})
    return out


blog = json.loads((R / "builder_log.json").read_text(encoding="utf-8"))
SHA = sha256(ASSET)
if SHA != blog.get("out_sha256"):
    print(json.dumps({"error": "asset sha %s != builder log %s" % (SHA, blog.get("out_sha256"))}))
    sys.exit(2)
c1, c2, c3 = runs("chain1*.log"), runs("chain2*.log"), runs("chain3*.log")
vdir = R / "views"
views = sorted(p.stem for p in vdir.glob("*.jpg") if not p.stem.startswith("contact_"))
vmeta = json.loads((vdir / "views_meta.json").read_text(encoding="utf-8")) if (vdir / "views_meta.json").exists() else {}
stale = sorted(k for k in views if k not in vmeta.get("views", {}))
pngs = sorted(p.stem for p in R.glob("*.png"))
meta = {
    "revision": "r02", "asset_sha256": SHA, "asset_bytes": ASSET.stat().st_size,
    "asset_path": "modular/buildings/%s.blend" % ID,
    "builder": {"script": "modular/buildings/build_%s_second_pass.py (revision copy *_r02.py)" % ID,
                "base": "cache/%s/assets/r00_baseline_c43c7459528f.blend" % ID,
                "wrapper": REL + "/tools/msee_build_views.py (runs the builder, refuses to render if anything is below z -0.021)",
                "log": REL + "/r02/builder_log.json", "stats": blog.get("stats", {}),
                "warnings": blog.get("warnings", [])},
    "official_set": {
        "script": "scripts/second_pass/sp_render.py (stock, unmodified)",
        "args": "--res 1100 --samples 24 --collection Asset_%s" % ID,
        "guard": REL + "/tools/msee_wait_build.py ran first in the same Blender session. It only reads files: it waits "
                 "until r02/builder_log.json is newer than the queue time and its out_sha256 equals the asset SHA, "
                 "then returns without touching the scene.",
        "engine": "Cycles CPU (OpenImageDenoise)", "views": OFFICIAL, "pngs_present": pngs, "out": REL + "/r02/",
        "inspection": REL + "/r02/inspection.json", "render_settings": REL + "/r02/render_settings.json",
        "runs": c2},
    "fresh_open": {"json": REL + "/r02/fresh_open_check.json", "runs": [r for r in c1[1:2]]},
    "extra_views": {
        "script": REL + "/tools/msee_views.py", "args": "--res 1000 --samples 16 --int-samples 24",
        "engine": vmeta.get("engine"), "out": REL + "/r02/views/", "camera_meta": REL + "/r02/views/views_meta.json",
        "views": views, "count": len(views), "views_without_meta_for_this_sha": stale,
        "runs": [dict(r, what="build + views A in one slot") for r in c1[:1]] + [dict(r, what="views B") for r in c3]},
    "comparisons": {
        "index": REL + "/r02/comparisons/comparisons_index.json",
        "committed": "M01 and DD19 (CC BY-SA 3.0) matched sheets; before/after sheets against r01",
        "cache_only": "cache/%s/r02_comparisons_cacheonly/ (M04, M05, ECE2019_BROWN, PB1137, ECE2019_RICE, ECN_HALL; "
                      "licence not stated)" % ID},
    "contact_sheets": [REL + "/r02/contact_sheet.jpg", REL + "/r02/views/contact_<group>.jpg"],
    "written": now}
(R / "render_meta.json").write_text(json.dumps(meta, indent=1), encoding="utf-8")

st_path = SP / "status.json"
st = json.loads(st_path.read_text(encoding="utf-8"))
st.update({
    "interior_status": {
        "level": "complete",
        "summary": "Three above-grade levels (1F, 2F, 3F) with slabs between sill and head lines, double-loaded "
                   "corridors, the two-storey Max W. Brown atrium with gallery, the guarded opening of stair 1S04 and "
                   "four entrance vestibules, NE lobby with the glazed bow, cafe, Rice Design Studio, cores and end "
                   "stairs. Basement (-4.85) and sub-basement (-11.70) are documented, not modelled (brief 1.5). "
                   "Layout outside the atrium, lobby, Rice studio and 1F corridor is an estimate.",
        "scope_exclusions": ["basement (-4.85 m) and sub-basement (-11.70 m): documented, not modelled"],
        "evidence": [REL + "/r02/views/contact_cutaways.jpg", REL + "/r02/views/contact_interiors.jpg",
                     REL + "/r02/views/contact_interiors_rooms.jpg", REL + "/r02/views/contact_plans.jpg"],
        "checked_revision": "r02"},
    "phase": "in_review", "current_revision": "r02", "current_asset_sha256": SHA,
    "blockers": sys.argv[1:], "updated_at": now})
st_path.write_text(json.dumps(st, indent=1), encoding="utf-8")
(SP / "pending_shell.md").write_text("# Pending shell work\n\nNo pending items (updated %s).\n" % now, encoding="utf-8")
print(json.dumps({"sha": SHA, "views": len(views), "stale_views": stale, "official_pngs": len(pngs),
                  "runs": [len(c1), len(c2), len(c3)], "phase": st["phase"], "reviews": len(st.get("reviews", []))}))
