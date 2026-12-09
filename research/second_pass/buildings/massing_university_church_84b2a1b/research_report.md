# University Church (`massing_university_church_84b2a1b`) — Research Report (Second-Pass Exterior + Interior Dossier)

```
STATUS: DONE

Changed:
- research/second_pass/buildings/massing_university_church_84b2a1b/interior_layout.md: created second-pass interior layout dossier covering floor counts & 31,964 GSF breakdown (12,728 GSF F1 CAD + ~12,350 GSF Basement + ~6,886 GSF F2/Gallery/Belfry), vertical slab & ceiling datums (West Nave +1.34 m / vault +11.35 m, South Gallery +6.40..+7.45 m, Connector +0.45 m, East Wing +1.66 m / +5.65 m with vaulted +11.40 m South Palladian room), mandatory sp_render below-grade exclusion & Basement documentation (UC B014 75-seat study lounge/shelter, B034-B096), measured F1 room/corridor/stair schedule (1H01-1H10, 1S01-1S05, UC 114, 134-196), post-2021 UC 114 273-seat classroom layout & 30-ft AV screen, calibrated Cycles linear-RGB finish palette, glazing anti-clipping checklist, and explicit gaps register
- research/second_pass/buildings/massing_university_church_84b2a1b/coverage_matrix.md: preserved exterior coverage matrix and appended 11-row interior evidence coverage matrix
- research/second_pass/buildings/massing_university_church_84b2a1b/README.md: added 2026-12-09 cross-reference in Section 7 linking to interior_layout.md while preserving all October & December 2026 exterior content
- research/second_pass/buildings/massing_university_church_84b2a1b/research_report.md: updated report for the 2026-12-09 interior evidence pass while preserving the 2026-12-08 exterior pass record below
- audit/massing_university_church_84b2a1b/second_pass/reference_index.json: updated mode to exterior_and_interior and indexed 8 new interior source records (25 verified sources + 1 excluded mismatch = 26 entries total) with URLs, dates, pixel dimensions, and SHA-256 hashes
- audit/massing_university_church_84b2a1b/second_pass/sources/OEP-PLAN-F1-2026_cad_1st_floor_and_exits_1600.jpg: 1120x1365 (169 KB) composite of official 2026 Purdue Space Management 1663-UC 1st-Floor AED & Emergency Exits CAD plans (Exterior Gross Area 12,728 GSF)
- audit/massing_university_church_84b2a1b/second_pass/sources/OEP-PLAN-F1-2026_local_metre_grid_1600.jpg: 1600x1010 (197 KB) 5-metre manifest-local (x, y) grid & GIS FID 797 V00-V19 overlay on 1663-UC 1st-Floor CAD plan (sx=15.830 px/m, sy=-15.922 px/m, RMS 0.16-0.20 m)
- audit/massing_university_church_84b2a1b/second_pass/sources/OEP-PLAN-BS-2026_cad_basement_grid_1600.jpg: 1600x1075 (193 KB) 5-metre manifest-local grid & GIS FID 797 overlay on official 2026 1663-UC Basement Floor Shelter-in-Place CAD plan (UC B014 & B034-B096)
- audit/massing_university_church_84b2a1b/second_pass/sources/OEP-AED-2026_south_narthex_114_wall_1600.jpg: 901x1600 (252 KB) downscaled April 13, 2026 interior colour photograph of South Narthex 1H01 / UC 114 doorway, 24x24-in striated charcoal-taupe carpet tiles, dark grey cove base, cream convector, off-white 6-panel Colonial door, AED, and Purdue room signage
- audit/massing_university_church_84b2a1b/second_pass/sources/REGISTRAR-UC114-2026_seating_chart_1600.jpg: 1600x1090 (242 KB) October 2026 Purdue Registrar official UC 114 classroom seating diagram (273 fixed stations across 3 banks x Rows A-S, 2 longitudinal aisles, I/J cross-aisle, 36 left-handed desks, 5 front wheelchair spaces)
- audit/massing_university_church_84b2a1b/second_pass/sources/DEBRIS-1960-INT_sanctuary_looking_south_balcony_1600.jpg: 1600x977 (398 KB) high-res crop from 1960 Debris p. 185 (IIIF 3500x4795 master) showing UC 114 looking South to cantilevered 9-panel South Balcony, 3 gallery windows, 4-panel gable louver, 3 double narthex doors, West arched windows, Doric pilasters, barrel-vaulted 12x12-in acoustic ceiling, and 2-tier brass globe chandeliers
- audit/massing_university_church_84b2a1b/second_pass/sources/DEBRIS-1962-INT_sanctuary_north_chancel_and_classroom_1600.jpg: 1600x1583 (555 KB) high-res composite from 1962 Debris p. 229 & 1965 Debris p. 236 (IIIF masters) showing UC 114 looking North to 3-step Chancel 136, 3-bay Georgian North reredos, 4-tier + 3x4 organ grilles, pedimented 1H02/1H03 portals, East Bay 4 blind arches, and B014 lecture inset
- audit/massing_university_church_84b2a1b/second_pass/sources/DEBRIS-1961-INT_basement_b014_and_corridor_door_1600.jpg: 1576x1600 (602 KB) high-res composite from 1961 Debris p. 221 showing West Basement UC B014 (cased E-W girders, acoustic coffers, paired basement hopper windows, B036 stage opening) and 6-panel Colonial 'CHURCH SCHOOL ROOM' door + checkerboard resilient tile floor
- audit/massing_university_church_84b2a1b/second_pass/sources/DEBRIS-1945-INT_east_wing_184_chapel_and_basement_1400.jpg: 1199x653 (161 KB) crop from 1945 Debris ID 23919 showing 1939 East Wing Room 184 original Chapel (beamed flat ceiling, 2-step chancel) and East Wing basement social room (running-bond CMU walls)

Verified:
- Visual inspection via `read_file` of all 9 newly saved interior source JPEGs in `audit/massing_university_church_84b2a1b/second_pass/sources/` plus `2024_road_school_university_church_first_floor.pdf`
- `python C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\cache\massing_university_church_84b2a1b\scratch\measure_cad.py` -> calibrated `1663-UC, 1st Floor` CAD (`sx=15.8298 px/m`, `sy=-15.9223 px/m`, RMS `0.157 m` X / `0.197 m` Y against GIS `FID 797`) and measured exact local `(x, y)` coordinates of all 1st-floor partitions, corridors (`1H01-1H10`), stairs (`1S01-1S05`), chancel steps (`136`), and rooms (`114, 134-196`)
- `python C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\cache\massing_university_church_84b2a1b\scratch\verify_interior_pkg.py` -> verified `json.load()` on `reference_index.json` & `viewpoint_log.json`, confirmed all 25 local JPEG paths exist on disk, verified all 9 new JPEGs are `161-602 KB` (`<= 2.5 MB` each, `2.77 MB` total), and matched all SHA-256 hashes (run after last edit)

Unverified:
- Wide post-2021 interior photograph of `UC 114` showing exact lecture-seat upholstery/tablet-arm model, exact 30-foot AV screen housing on Chancel `136`, and whether the 8 historic 2-tier brass chandeliers remain alone or were supplemented by modern LED pendants (no public CIE/ITaP/news wide classroom photo exists; seat count `273`, row/aisle grid, and AV list are verified via `REGISTRAR-UC114-2026`)
- 2nd-floor architectural CAD plan for the leased 1939 East Wing (`z = +5.65 m`, `~3,900 GSF`): Purdue OEP posts only 1st-Floor and Basement CAD maps publicly (`wp-json` media endpoint returned HTTP 401 and was not bypassed); F2 room subdivisions are bounded estimates (`E`) over F1 bearing walls & `1S04/1S05` stairs
- Exact internal split-level stair riser geometry at the East end of Connector corridor `1H08` (`+0.45 m` Connector to `+1.66 m` East Wing F1)
- Exterior rear/alley items retained from 2026-12-08 pass: `F-N3` East Wing North gable flanking window count, `F-E3` F2 window repeats, and Bell Tower N/W `3x6` belfry repeats (note: `OEP-PLAN-F1-2026` newly resolves F1 window counts on `F-N2` Connector North and `F-E3` East Wing East alley)

Skipped (out of scope):
- Editing `.blend` assets, builder scripts (`modular/buildings/`), shared manifest/README files, or launching Blender (`SESSION_2026-12-08.md` §C research-only rules)

Concerns:
- Critical modeling constraints for the builder: (1) keep all `.blend` geometry at `z >= 0.00 m` so `sp_render.py`'s `add_ground()` does not drop `SP_Ground` (`UC B014` and basement rooms are documented in `interior_layout.md` §3 and excluded below `z = 0.00 m`; back East Wing `z = 0.40..1.25 m` basement windows with dark shadow-boxes clamped at `z >= +0.02 m`); (2) place zero intermediate floor slabs in `UC 114` (`tall arched windows z = 1.91..7.88 m`; cantilevered South Balcony ends at `y = -11.00 m` south of Bay 1); and (3) vault the 1939 East Wing's 2nd-floor South room ceiling up to `z >= +11.40 m` so no ceiling slab cuts across the giant South Palladian arch (`z = 6.53..10.99 m`).
```

---

## Previous Checkpoint (2026-12-08 Exterior Research Pass — Preserved)

- **Exterior dossier files committed in 2026-12-08 pass:** `README.md`, `discrepancy_checklist.md` (`D1–D10`), `coverage_matrix.md` (exterior rows), `viewpoint_log.json` (10 viewpoints + 6 close-ups), `reference_index.json` (16 verified exterior sources + 1 excluded `V2`), and 16 exterior source JPEGs in `audit/massing_university_church_84b2a1b/second_pass/sources/` (`70–953 KB` each).
- **Key exterior verifications preserved:** South-facing 4-column portico (`F-S1`) on 1959 West Sanctuary (`UC 114`), NE Bell Tower & `33.62 m` octagonal verdigris copper spire (`T-1`), 1-storey 6-bay North Connector loggia (`F-S2`), and 2-storey + raised-basement 1939 Westminster East Wing (`F-S3` Palladian gable, `F-W3` 6-bay courtyard wall), with 2018 QL2 3DEP LiDAR roof/spire plane fits (`RMS 0.026–0.039 m` above `z0 = 187.75 m NAVD88`).
