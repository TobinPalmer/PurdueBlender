# MSEE second pass (Rossen next30): handoff

- Building: Materials Science and Electrical Engineering (MSEE), id `materials_science_and_electrical_engineering_msee`, README second-pass rank 12.
- Agent conversation: `6176010b-89b2-4773-ad59-77df84da53b4`; coordinator `caedf53d-cd98-484b-9f9e-864ecb70a98c`.
- Brief: `audit/second_pass_rossen_next30/AGENT_BRIEF.md` (authority). Scene name in the file is `Scene` (the launch prompt's `Building_...` scene name does not exist; registry and manifest say `Scene`).
- Base asset (first pass R6, graded 8.2): SHA-256 `c43c7459528fc5858842823ca3d45ecc518413f1bf4acff0b197bb48586e8701`, 524,054 bytes; exact copy `cache/.../assets/r00_baseline_c43c7459528f.blend`.

## State

- Phase: research. Baseline 13-view render into `baseline_next30/` queued (waiting for a Blender slot).
- No revision built yet. No review yet.

## Baseline facts (from inspection)

- 1200 objects (1193 meshes), no `AssetRoot` (every object unparented) -> r01 must create `AssetRoot` at identity and parent all.
- Flat roof at z 14.9 plus an unsupported glazed "atrium roof monitor" box; the real roof (aerial + photos) is a red clay-tile hipped perimeter band around a flat membrane centre with rooftop units.
- Schematic interior in sub-collection `MSEE_SCHEMATIC_INTERIOR_NOT_AS_BUILT` and loose items; stray site items (R2 planters/shrubs/apron), a preview camera and two AREA preview lights inside the asset.

## Next steps

1. Finish baseline (renders, contact sheet, fresh-open check), commit.
2. Research: LiDAR (Indiana statewide 2018 COPC), photos (Commons, Purdue ECE/news, Flickr pages), floor plans / evacuation maps, interior (Max W. Brown Atrium, Rice Design Studio, basement lecture rooms).
3. Build r01 with `modular/buildings/build_materials_science_and_electrical_engineering_msee_second_pass.py` (+ `_r01.py` copy).
