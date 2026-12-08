# HANDOFF: Matthews Hall (MTHW), massing_matthews_hall_mthw_9326885 (rank 36)

Updated 2026-12-07 19:15 EST by the modeler (conversation 7eb161cc-f77a-4086-83cd-81453318ca39).
Mode: exterior-only (brief 1.6). Split research (brief 1.7): research lead 9c21cbe3-80b4-4a26-8d38-3ee0eb04cfa4
owns `research/second_pass/buildings/massing_matthews_hall_mthw_9326885/`, `second_pass/sources/` and
`second_pass/reference_index.json`. Think-like-claude rules (brief 1.8) apply. Work lives on master (no per-building
branch since the 22:10Z restart).

## State
- Asset still the first-pass file: `modular/buildings/massing_matthews_hall_mthw_9326885.blend`, SHA-256
  `ce113b68201797cc...ff69` (141440 bytes). Exact cache copy: `cache/massing_matthews_hall_mthw_9326885/assets/base_ce113b68.blend`.
- Baseline inspection done (`baseline_next30/inspect_full.json`); baseline fresh-open + north/south renders done before
  the restart; the other 11 baseline views are step 0 of the queued job below.
- Research: dossier answers 1 and 2 adopted (see `r01/change_log.md`). RESEARCH ANSWER 3 arrived 19:09 EST (research
  commit 72377119: S grid/louvers, S portico width/depth/doors, portico order to cornice top 5.38, tablets, north wing
  water table/blinds/penthouse, eave reach +0.26..0.30 beyond FID 235). Adoption into the builder in progress.
- r01 builder (`modular/buildings/second_pass/build_massing_matthews_hall_mthw_9326885_second_pass.py`) has the S01
  detail pass (18:00-18:30): tiered windows with cross muntins, soldier flat arches over F1/F2, soldier tablets,
  Corinthian S portico with dentils, frieze panels, limestone back wall, ornamental door bands, diamond-lattice
  doors and the centre-door sign. Band/eave detail pass (18:47-19:08): carved-band UV groove material on belt/band3/
  bed (lattice, dentils, egg-and-dart), single eave consoles at ~0.96 m with soffit coffers + diamonds and ochre frieze
  panels, diagonal corner consoles, leader belt jogs and leaders nudged clear of consoles (<= 0.116 m, EST). Express
  dry run 19:07 exit 0 (in memory, not saved): `r01/diag_build.json`, 38 meshes, 32580 faces, 143 cutters, main wall
  795 faces, 172 consoles.
- Queued in Blender, main queue (background task-883 of this conversation, started 17:39 EST, position ~23 of 29 at
  18:20): `tools/chain.py` + `r01/chain_spec_resume.json` = 11 baseline views, builder (reads the builder file when the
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
3. Fix findings in r02+ and adopt RESEARCH ANSWER 3 when it lands.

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
