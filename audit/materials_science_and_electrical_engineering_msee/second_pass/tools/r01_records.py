"""Write r01 render_meta.json, status.json and pending_shell.md; locate roof_spec.json (plain Python)."""
import json, os, time
from pathlib import Path

ID = "materials_science_and_electrical_engineering_msee"
SP = Path(__file__).resolve().parent.parent
WC = SP.parents[2]
SHA = "3dbb22bfffbe5df20a0d5fa910c4665de3c7eacad38e7b19ec80e8cfb33c4aa6"
REL = "audit/%s/second_pass" % ID
OFFICIAL = ["north", "south", "east", "west", "northeast", "northwest", "southeast", "southwest",
            "roof", "eye_south", "eye_north", "eye_east", "eye_west"]
now = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())

views = sorted(p.stem for p in (SP / "r01" / "views").glob("*.jpg") if not p.stem.startswith("contact_"))
meta = {
    "revision": "r01", "asset_sha256": SHA, "asset_path": "modular/buildings/%s.blend" % ID,
    "official_set": {
        "script": REL + "/tools/sp_render_grade.py (exact copy of scripts/second_pass/sp_render.py plus --ground-z)",
        "args": "--res 1100 --samples 24 --collection Asset_%s --ground-z 0" % ID,
        "why_ground_z": "basement and sub-basement put the true z-min at -12.0 m; ground plane and framing use z 0 (SW terrace / 1st floor)",
        "engine": "Cycles CPU (OpenImageDenoise)", "views": OFFICIAL, "out": REL + "/r01/",
        "inspection": REL + "/r01/inspection.json", "render_settings": REL + "/r01/render_settings.json",
        "duration_s": 683},
    "extra_views": {
        "script": REL + "/tools/msee_views.py", "args": "--res 1000 --samples 16 --int-samples 24",
        "out": REL + "/r01/views/", "camera_meta": REL + "/r01/views/views_meta.json (if present)",
        "views": views, "count": len(views),
        "runs": [
            {"views": "first 29 views (matched, elevations, close-ups, cutaways, plans, first atrium views); the wrapper timed out at 3600 s after i_atrium_gallery",
             "log": ".git/next30/logs/blender_%s_20261207_034844_255436.log" % ID},
            {"views": "i_rice,i_cafe,i_lobby,i_corridor_1F,i_corridor_3F,i_lecture_B,i_sb", "duration_s": 1217,
             "log": ".git/next30/logs/blender_%s_20261207_050105_6912.log" % ID}]},
    "comparisons": {
        "index": REL + "/r01/comparisons/comparisons_index.json",
        "committed": "M01 and DD19 (CC BY-SA 3.0) matched sheets; before/after sheets against baseline_next30",
        "cache_only": "cache/%s/r01_comparisons_cacheonly/ (M04, M05, ECE2019_BROWN, ECE2019_RICE, ECN_HALL; licence not stated)" % ID},
    "contact_sheets": [REL + "/r01/contact_sheet.jpg", REL + "/r01/views/contact_<group>.jpg"],
    "written": now}
(SP / "r01" / "render_meta.json").write_text(json.dumps(meta, indent=1), encoding="utf-8")

st_path = SP / "status.json"
old = json.loads(st_path.read_text(encoding="utf-8")) if st_path.exists() else {}
st = {
    "building_id": ID, "rank": 12, "agent_conversation_id": "6176010b-89b2-4773-ad59-77df84da53b4",
    "mode": "exterior_and_interior",
    "interior_status": {"level": "complete",
                        "summary": "Five levels (SB, B, 1F, 2F, 3F) with slabs between sill and head lines, double-loaded corridors, Max W. Brown atrium with feature stair, Rice Design Studio, cafe, lobby, tiered basement lecture hall, cores and end stairs. Layout is an estimate except the atrium, Rice studio and 1F corridor (photos).",
                        "evidence": [REL + "/r01/views/contact_cutaways.jpg", REL + "/r01/views/contact_interiors.jpg"],
                        "checked_revision": "r01"},
    "phase": "in_review", "current_revision": "r01", "current_asset_sha256": SHA,
    "reviews": old.get("reviews", []),
    "best_score": old.get("best_score"), "best_interior_score": old.get("best_interior_score"),
    "accepted": False, "confirmed": False,
    "final_status": None, "final_revision": None, "final_asset_sha256": None,
    "blockers": [], "updated_at": now}
st_path.write_text(json.dumps(st, indent=1), encoding="utf-8")
(SP / "pending_shell.md").write_text("# Pending shell work\n\nNo pending items (updated %s).\n" % now, encoding="utf-8")

hits = []
for base in (WC / "audit" / ID, WC / "research" / "second_pass" / "buildings" / ID):
    for root, _, files in os.walk(base):
        hits += [os.path.relpath(os.path.join(root, f), WC) for f in files if f == "roof_spec.json"]
print(json.dumps({"views": len(views), "status_phase": st["phase"], "reviews": len(st["reviews"]), "roof_spec": hits}))
