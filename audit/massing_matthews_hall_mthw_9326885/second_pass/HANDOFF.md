# HANDOFF: Matthews Hall (MTHW), massing_matthews_hall_mthw_9326885 (rank 36)

Updated 2026-12-07 19:37 EST by the modeler (conversation 7eb161cc-f77a-4086-83cd-81453318ca39).
Mode: exterior-only (brief 1.6). Split research (brief 1.7): research lead 9c21cbe3-80b4-4a26-8d38-3ee0eb04cfa4
owns `research/second_pass/buildings/massing_matthews_hall_mthw_9326885/`, `second_pass/sources/` and
`second_pass/reference_index.json`. Think-like-claude rules (brief 1.8) apply. Work lives on master (no per-building
branch since the 22:10Z restart).

## State
- Asset still the first-pass file: `modular/buildings/massing_matthews_hall_mthw_9326885.blend`, SHA-256
  `ce113b68201797cc...ff69` (141440 bytes). Exact cache copy: `cache/massing_matthews_hall_mthw_9326885/assets/base_ce113b68.blend`.
- Baseline inspection done (`baseline_next30/inspect_full.json`); baseline fresh-open + north/south renders done before
  the restart; the other 11 baseline views are step 0 of the queued job below.
- Research: dossier answers 1, 2 and 3 adopted (see `r01/change_log.md`). ANSWER 3 (research commit 72377119, 19:09
  EST) adopted 19:15-19:37: S portico depth 1.95 + 0.27 cap, order 0.24 / 0.52 / 3.54-3.98 / 4.32 / 4.91 / 5.09 /
  5.38, doors 2.58 / 2.68 / 3.46 + continuous scroll header 3.46-3.68, lanterns 2.04-2.81, tablets 4.65-4.91 (1.38 S,
  1.20 E/W/N returns), louvers 0.65-0.97, north wing water table 1.40 + blind pairs (F1 1.40-3.55, F2 6.68-9.00 over
  6.56-6.68 sills, 3 pairs on the W), NE projection water table, penthouse plan/heights, eave reach (tile flare +0.28
  past the drip line + half-round gutter, goosenecks into it), fascia top 14.30, N return windows 1.68 + tablets.
  Kept own S01 values (deviations 7 and 9; RESEARCH REQUEST 4): pier group, frieze relief size, dentil pitch 0.072,
  window tier rails 0.37 / 0.72, single eave consoles (deviation 8).
- r01 builder (`modular/buildings/second_pass/build_massing_matthews_hall_mthw_9326885_second_pass.py`) has the S01
  detail pass (18:00-18:30): tiered windows with cross muntins, soldier flat arches over F1/F2, soldier tablets,
  Corinthian S portico with dentils, frieze panels, limestone back wall, ornamental door bands, diamond-lattice
  doors and the centre-door sign. Band/eave detail pass (18:47-19:08): carved-band UV groove material on belt/band3/
  bed (lattice, dentils, egg-and-dart), single eave consoles at ~0.96 m with soffit coffers + diamonds and ochre frieze
  panels, diagonal corner consoles, leader belt jogs and leaders nudged clear of consoles (<= 0.116 m, EST). Express
  dry run 19:35 exit 0 after the A3 adoption (in memory, not saved): 39 meshes, 34178 faces, 145 cutters, main wall
  802 faces, 172 consoles, new `MTHW_Main_RoofFlare`. Known-good copies in the cache: `scratch/build_good_1908.py`
  (pre-A3 = commit 967f053d) and `scratch/build_good_a3.py` (this commit).
- Queued in Blender, main queue (background task-883 of this conversation, started 17:39 EST, position 13 of 25 at
  19:34): `tools/chain.py` + `r01/chain_spec_resume.json` = 11 baseline views, builder (reads the builder file when the
  step starts, saves the asset), fresh-open check -> `r01/fresh_open.json`, 13 standard views -> `r01/`, close-ups
  (`tools/views_rev.json`) -> `r01/closeups/`, photo-matched views (`tools/views_match.json`) -> `r01/matched/`.
- 18:40: `tools/views_match.json` written (m_s01, m_s02, m_s04, m_s07, m_s10; EST camera fits, method and residuals in
  `tools/match/README.md`, overlays `tools/match/o_*.jpg`). `views_rev.json` gained cu_s_doors, cu_s_capitals,
  cu_e_portal, cu_n7. Both files are read when their chain step starts, so task-883 picks them up.
- Camera-fit hints for REQUEST 3: at the 27 mm S01 camera the photo portico is ~8.15 m wide (model 8.61) and the
  photo eave reaches ~0.5 m further out at each S corner than the GIS drip line (EST, not adopted).

## Next steps
1. When task-883 finishes: read the log tail, `r01/fresh_open.json` (SHA, gates), the renders; cache copies of the
   asset and builder; comparison and before/after sheets; status `in_review`; commit r01.
2. First independent primary review (exterior-only, reviewer rule 1 line from brief 1.8 in the prompt).
3. Fix findings in r02+; act on RESEARCH ANSWER 4 when it lands.

## Tools (this building)
- `tools/chain.py`: runs several batch scripts in one Blender process (queue is long).
- `tools/cutaways.py`: interior-status section renders (sp_render lighting).
- `tools/views_extra.py`: close-up and photo-matched cameras with sp_render lighting.
- `tools/inspect_full.py`: full object/material/scene inspection.
- `tools/mthw_build_diag.py`: read-only dry run of the builder (never saves; express lane).
- `tools/mthw_api_probe.py`: Blender 5.2.3 node-socket / boolean-solver probe.
- `tools/sheet.py`, `tools/make_rev_spec.py`, `tools/views_rev.json`: comparison sheets and revision chain specs.
- `tools/match/match_tool.py grid|fit`: photo picks -> Blender camera fit + wireframe overlay (numpy/PIL, no Blender).
- `cache/<id>/scratch/crop_ruler.py <src> <out> x0 y0 x1 y1 scale [step]`: photo crops with source-pixel rulers.
