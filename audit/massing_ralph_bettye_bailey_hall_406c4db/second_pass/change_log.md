# Ralph & Bettye Bailey Hall (BALY): second-pass change log

Building id `massing_ralph_bettye_bailey_hall_406c4db`, rank 44, mode exterior-only (brief 1.6), split research mode (brief 1.7).

## baseline (2026-12-07)

- Asset `modular/buildings/massing_ralph_bettye_bailey_hall_406c4db.blend`, SHA-256 `99e0f25c9028151179f7c28a98f2b358ad65b64c4f4bdbbc81f8658816f23b76`, 247,714 bytes (verified with Python hashlib).
- Exact copy kept at `cache/massing_ralph_bettye_bailey_hall_406c4db/assets/baseline_99e0f25c9028.blend` (same SHA).
- Baseline checks (inspection dump, fresh-open check, cutaways at z 1.2 / 5.5 and the 13-view `sp_render` set) are run by `tools/driver.py` from `baseline_next30/driver_spec.json` in one Blender session. Every step opens the byte-identical **cache copy**, not the official path, so a later r01 save cannot leak into the baseline outputs. Results go to `baseline_next30/` and `interior_status/`. Status: queued (main run_blender queue).
- First-pass content (from its builder `audit/ralph_bettye_bailey_hall/build_bailey_hall_detail.py`, read-only): one mesh "Ralph & Bettye Bailey Hall"; red-brick material with external image textures (must not survive: portability); a flat schematic first-floor plate (Bailey_Schematic_* materials); a 10.18 m "tower" reaching x = -15.21 that the research dossier does not support (the west entrance is a recessed bay with a canopy, not a tower).
- Tools written (all under `audit/massing_ralph_bettye_bailey_hall_406c4db/second_pass/tools/`): `inspect_asset.py` (JSON dump of collections, objects, materials, bounds), `cutaways.py` (cheap Cycles cutaways per axis and plan cuts, never saves), `driver.py` (runs several scripts in one Blender session from a JSON spec; fails closed on the first error).
