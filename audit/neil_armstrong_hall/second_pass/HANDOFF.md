# HANDOFF: neil_armstrong_hall (Rossen next30 batch, rank 18)

Agent conversation: 3aa93f82-3c80-43b6-87fb-0f8776d06b37. Coordinator: caedf53d-cd98-484b-9f9e-864ecb70a98c.
Brief: `audit/second_pass_rossen_next30/AGENT_BRIEF.md` (authority; re-read after any compaction).

## State (2026-12-07)

- Asset on disk = **r8** (imported Oct 2026 user-directed revision), SHA `e899a2878020ad556822b073aa34902907cd50c9bc0220ac58f439887e950915`, 1,560,717 bytes. Cache copy: `cache/neil_armstrong_hall/assets/r08_e899a2878020.blend`.
- Baseline (this batch): `baseline_next30/` = fresh-open JSON + 13-view Cycles render of r8. 234 objects / 207 meshes; root identity OK; no libraries/images.
- Builder: `modular/buildings/build_neil_armstrong_hall_second_pass.py` (runs on the saved asset in place; deletes `DELETE_PREFIX` objects and rebuilds the `ARMS_SP_*` shell; relocates kept first-pass interior objects via INTERIOR_OFFSET (-4,18,0)).
- First-pass asset with interior (base for reuse): `cache/neil_armstrong_hall/base_assets/first_pass_54ec1d8_R12.9.blend` (SHA d8c78374...f7, 446 objects).
- Next revision number: **r09**; next review folder **review_r03**.

## User decisions (r3-r8, authoritative; never revert silently)

West wing = plain rectangle with straight 45-degree west wall, only the glass top floor curved (4 m sag); red roof band 6.5 m wide, 0.42 m eave, flat top, NW point tilts up 4 m, triangular soffit hole with strut at 58%; 9.6 m glazed doors bay (six 1.6 m panes), square inward entrance corner; SE wedge flush, no notch; loading dock x 16-21 south, windowless ground level; rear entrance doors at base of the sunshade curtain wall; no roof windows. See `change_log.md` r3-r8.

## Next steps

1. Research interior (sources downloaded to cache; copy downscaled into `sources/`; update `reference_index.json`; write `research/second_pass/buildings/neil_armstrong_hall/interior_layout.md`; resolve the 4-window-row vs "lower level + 3 floors" question).
2. Build r09: full interior (slabs, atrium with red sloped soffit + walkways + glazed lab wall + Apollo capsule + exhibitry wall, corridor with jog and cores, lecture halls 1010/B061/B071 in the west wing/west end, labs/offices), transmissive glazing, exterior fixes.
3. Render r09 (absolute paths!), comparisons, change log, commit; primary review_r03.

## Open findings / notes

- review_r02 (r2-era, 6.95) findings mostly addressed by r3-r8; remaining: brick tone, window details, curtain-wall grid to ground, north wide gridded bay on west wing.
- Always pass ABSOLUTE output paths to sp_render.py and Blender save/render calls.
