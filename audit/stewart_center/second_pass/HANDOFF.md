# stewart_center second pass: HANDOFF (Rossen agent 19ed0924)

Updated 2026-12-07 ~11:20Z.

## State
- Mode exterior_and_interior (wave 1). Base asset = first pass r4, sha a10c5e28e0e9 (graded 8.0).
- Builder: `modular/buildings/build_stewart_center_second_pass.py` (~1930 lines). Run on the exact base copy
  `cache/stewart_center/assets/base_firstpass_a10c5e28e0e9.blend`:
  `python audit/second_pass_rossen_next30/tools/run_blender.py --building stewart_center -- <base copy> --python modular/buildings/build_stewart_center_second_pass.py -- --out <ABS out.blend> --report <ABS report.json>`
  It deletes the first-pass exterior families (GIS/South/Ext/North/...), rebuilds all faces, roofs and the
  interior shell, moves/refits every first-pass interior object (none deleted), adds new interior geometry
  through a (group, material) accumulator (objects `STW2_<group>_<mat>`), purges, packs and saves compressed.
- Interior evidence renders: `audit/stewart_center/second_pass/tools/render_interiors.py` (plan cuts with a
  cut-plane fill light, sections, 13 interior views, glazing close-ups, aerial). Never saves the blend.
- Reviewer prompt template (rules copied verbatim from brief section 10):
  `audit/stewart_center/second_pass/review_prompt_template.md`.
- Last commits: 9943cbf, 6559a72 (r01 WIP). No official revision built yet; no reviews yet.

## Next steps
1. Test build with sections 21-25 (south rooms, Welcome, theatre, offices, upper floors) + Fowler lighting,
   flown Loeb house curtain, Ringel light energy; preview renders in `cache/stewart_center/preview_b`.
2. Official r01 build to `modular/buildings/stewart_center.blend`, copy builder to `..._r01.py`,
   fresh_open_check, 13-view sp_render set (ABSOLUTE out dir) + interiors, before/after sheet, change_log r01.
3. Primary review r01 (new reviewer, template above), then iterate r02+.

## Open findings / watch list
- Plan cuts: merged accumulator objects cannot be hidden per level; the fill light fixes the dark floors.
- Loeb capacity matched to 1,011 (743 + 268); Fowler 388.
- Fly tower vent at 24.0 m exceeds local_bounds Z 22.5 (LiDAR; documented in the dossier).
