STATUS: DONE_WITH_CONCERNS

Changed:
- research/second_pass/buildings/agricultural_administration_building/README.md: extended dossier post-`review_r01` (`7.35/10`) and resolved all pending modeler/reviewer measurements — proved East Wing 3-bay addition dates to 1928–29 (`bot/10470, 29142`, `pb 2018`), reconciled basement/panel/plinth `Z` chain (`0.35..1.91 m` arches, `0.66 m` keystone to `2.57 m`, `1.17..2.23 m` dark-brick panels, `3.02..3.36 m` `+0.10 m` pilaster plinths), measured 3-tier sash rails (`0.32 H`, `0.62 H`), F1 flat jack-arch vs. F2 segmental-arch 2-step crossettes, sculpted Ionic volute capitals (`1.00 m` pilasters) vs. smooth corner necking (`1.45 m` piers), North `E05` `0.28 m` thin doorway lintel (`Z=4.94..5.22 m` freeing `'A.D. 1908.'` + `1.42 m` winged scroll cartouche) & 3-column (`1.04 | 0.40 | 1.04 m`) door/transom, East `E2` `AGAD3` surround & outward L-crossettes (`6.57..6.89 m`), and 6-bay West `E00` 1D homography (`W1` pair, `Y=+8.45` pilaster, `Y=+7.16` base step to `1.72 m` plinth, `W2` brick-arched door/stair, and `4` plain brick-arched singles `W3–W6`)
- research/second_pass/buildings/agricultural_administration_building/discrepancy_checklist.md: added Section A (`r01` saved asset `f5375efb...` renders & `review_r01` `7.35/10` findings, distinguishing staged `_r02.py` fixes from open `r03` builder items) while preserving Section B (`baseline` `58aa4ae1...`)
- research/second_pass/buildings/agricultural_administration_building/coverage_matrix.md: added `S14`, `S15`, and 31-MP `pb:3054` coverage and updated `E00` (6 bays), `E10` (1928–29 addition), and secondary courtyard trim status
- research/second_pass/buildings/agricultural_administration_building/viewpoint_log.json: updated `V07–V09, V11–V14` and added `V15_NORTH_EVENTS_SPRING_OVERCAST` (`S14`) and `V16_INDIANAMAP_NATIVE_ORTHO_2023` (`S15`)
- audit/agricultural_administration_building/second_pass/reference_index.json: updated source records `S01–S13` and indexed `S14`, `S15`, and 31-MP `pb:3054` detail sheet
- audit/agricultural_administration_building/second_pass/sources/photo_purdue_events_north_spring_overcast.jpg: staged official Purdue Events spring overcast North elevation snapshot (`1200x800`, 0.28 MB)
- audit/agricultural_administration_building/second_pass/sources/aerial_indianamap_2023_ortho_context.jpg: staged native 3-inch Indiana GIO orthophoto context (`1600x1400`, 0.35 MB)
- audit/agricultural_administration_building/second_pass/sources/archival_pbuildings_3054_31mp_details.jpg: staged 31-MP `pbuildings:3054` architectural detail sheet (`1600x1000`, 0.54 MB)

Verified:
- `python 'C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\cache\agricultural_administration_building\refs\master_hunt\verify_homography_and_audit.py'` -> solved exact 3-point 1D homography on `Edge E00` (`W1=+12.32, pilaster=+8.45, base_step=+7.16, W2=+5.95, W3=+2.34, W4=-0.83, W5=-4.07, W6=-7.10 m`) and calibrated `S09` `43.108 px/m` vertical portal coordinates (`doorway lintel 4.94..5.22 m`, `A.D. 1908. center 5.51 m`, `ERECTED center 5.80 m`, `cartouche center 6.10 m`)
- `python 'C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\cache\agricultural_administration_building\refs\new_hunt\measure_all_addenda.py'` -> verified `S07` `46.8 px/m` basement/crossette rulers (`0.35..1.91 m` arches, `0.66 m` keystone to `2.57 m`, `1.17..2.23 m` base panels), `S02` LiDAR `E12` courtyard grade (`median -0.21 m`), and `bot/10470, 29142` 1928–30 addition records
- `python 'C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\cache\agricultural_administration_building\refs\master_hunt\validate_dossier.py'` -> `VALIDATED: reference_index=15 sources, viewpoint_log=16 viewpoints, staged_jpegs=20 (max 0.70 MB), missing_repo_paths=[]`

Unverified:
- Contemporary post-2000 ground-level close-up photographs of the South courtyard walls (`Edges E12, E13–E17, E18`) and West facade (`Edge E00`) - verified absent across `events.purdue.edu` place API (`FORS, EEL, FPRD, PFEN, AGAD`), 1,092 Wikimedia Commons Purdue files, Flickr, Purdue websites, neighbor dossiers, and 33 `pbuildings` IIIF v2 master scans (`S13`); bay counts and plain-brick segmental-arch + stone-lug-sill secondary vocabulary are constrained by 1909–1978 archival photos/aerials (`S10, S12`), 2023 3-inch orthophotos (`S01, S15`), 2018 LiDAR (`S02`), and OSM (`S11`)
- Exact bay count (`1` vs `0` or `2` single windows) on the shaded `6.19 m` West Wing East courtyard return (`Edge E18`) - partially in shadow in `pbuildings/2046` (`±1 bay` uncertainty)

Skipped (out of scope):
- Asset `.blend` / builder `.py` edits, Blender renders, and `status.json` / `change_log.md` / `HANDOFF.md` modifications (modeler write set; research-only agent rules)
- Interior floor-plan research and modeling (`exterior_only` mode per brief 1.6; interior presence noted in `README.md` Section 9)

Concerns:
- Uncommitted modeler WIP files (`change_log.md`, `status.json`, `build_agricultural_administration_building_second_pass.py`, `_r02.py`, `baseline_next30/_eye_ew/`) remain untouched on disk per addendum section A; the next builder turn should run full 13-view renders (`review_r01` deduction `-0.45 pt`) and fold in Section A items `A5–A7` (`0.28 m` North doorway lintel + 3-col door/transom, 6-bay West `E00` + `1.72 m` plinth step, sculpted Ionic capitals + `+0.10 m` pilaster plinths).
- `sp_render.py` places `SP_Ground` at `min_z`; keep `min_z >= 0.00 m` across `Asset_agricultural_administration_building`.
