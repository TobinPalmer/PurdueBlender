# University Church (`massing_university_church_84b2a1b`) — Research Report

```
STATUS: DONE

Changed:
- research/second_pass/buildings/massing_university_church_84b2a1b/README.md: preserved Oct 2026 checkpoint (lines 1-80) and appended full second-pass construction-ready exterior brief (Sections 1-8: superseded claims, manifest-local V00-V19 coordinates & LiDAR datum, roof/wing/tower elevation table, per-face/per-floor opening schedules F-S1/F-E1/F-W1/F-N1/T-1/F-S2/F-N2/F-S3/F-W3/F-N3/F-E3, 3D relief profiles, multi-view material/colour table, interior evidence note, and explicit gaps register)
- research/second_pass/buildings/massing_university_church_84b2a1b/discrepancy_checklist.md: documented and resolved D1-D10 against the first-pass builder (`build_massing_university_church_84b2a1b.py`) and previews (`preview.png`, `preview_east.png`, `preview_plan.png`)
- research/second_pass/buildings/massing_university_church_84b2a1b/coverage_matrix.md: tabulated exterior evidence strength across all faces, roofs, tower stages, and materials (~85-88% facade area & 100% roof/tower massing directly verified)
- research/second_pass/buildings/massing_university_church_84b2a1b/viewpoint_log.json: reconstructed 10 distinct camera/ortho viewpoints and 6 detail close-up targets in manifest-local metres
- research/second_pass/buildings/massing_university_church_84b2a1b/research_report.md: recorded completion report, verification checks, unverified rear/alley gaps, and out-of-scope items
- audit/massing_university_church_84b2a1b/second_pass/reference_index.json: indexed 16 verified sources (plus 1 explicitly excluded mismatch V2) with URLs, authors, licenses, capture/retrieval dates, SHA-256 hashes, face coverage, and local camera poses
- audit/massing_university_church_84b2a1b/second_pass/sources/COMMONS-PAN-2013_south_daylight_1600.jpg: downscaled 1600x1200 snapshot from 4000x3000 CC BY 3.0 overcast daylight photo
- audit/massing_university_church_84b2a1b/second_pass/sources/COMMONS-PAN-2013_detail_crops_1600.jpg: 1:1 native-resolution crops of portico pediment/oculus/gallery, 3 doors/swan's-neck pediment, 3 East Nave arched windows, Bell Tower/urns/lantern/spire, and Connector arcade
- audit/massing_university_church_84b2a1b/second_pass/sources/PINOLA-2023_sw_portico_nave_dusk_1600.jpg: 1600x1067 SmugMug X5 upgrade of V1 (2023-12-10) showing post-2021 Purdue sign and Union Club Hotel context
- audit/massing_university_church_84b2a1b/second_pass/sources/PURDUE-DB464_south_courtyard_eastwing_1400.jpg: Purdue Campus Historic DB #464 photo showing full 6-bay Connector loggia, switchback ADA ramp, and 1939 East Wing W courtyard facade
- audit/massing_university_church_84b2a1b/second_pass/sources/DEBRIS-1960_south_full_complex_1600.jpg: 1960 Debris p. 185 full South frontal elevation of 1959 Sanctuary + Spire + Connector + 1939 East Wing
- audit/massing_university_church_84b2a1b/second_pass/sources/DEBRIS-1963_east_wing_south_gable_frontal_1600.jpg: 1963 Debris p. 245 dead-frontal close-up of 1939 East Wing South Palladian gable, oval oculi, and carved blind tablets
- audit/massing_university_church_84b2a1b/second_pass/sources/DEBRIS-1965_sanctuary_portico_frontal_1600.jpg: 1965 Debris p. 236 dead-frontal South Portico & Spire calibration photo
- audit/massing_university_church_84b2a1b/second_pass/sources/DEBRIS-1959_west_grant_st_5arches_1600.jpg: 1959 Debris p. 198 SW oblique across Grant & North St proving 5 tall arched windows on West Nave wall
- audit/massing_university_church_84b2a1b/second_pass/sources/DEBRIS-1957_east_wing_entrance_closeup_1600.jpg: 1957 Debris p. 249 close-up of 1939 East Wing South entrance steps & SW bay
- audit/massing_university_church_84b2a1b/second_pass/sources/DEBRIS-1962_chancel_north_wall_interior.jpg: 1962 Debris p. 229 North Chancel interior view proving windowless North exterior chancel wall
- audit/massing_university_church_84b2a1b/second_pass/sources/IND-ORT-2023_3in_leafoff_uc_tight.jpg: 2023 IndianaMap 3-in leaf-off orthophoto tight crop (SW lean)
- audit/massing_university_church_84b2a1b/second_pass/sources/IND-ORT-2023_3in_leafoff_context_1600.jpg: 2023 IndianaMap 3-in leaf-off site context with surrounding campus buildings
- audit/massing_university_church_84b2a1b/second_pass/sources/IND-ORT-2018_3in_leafoff_uc_tight.jpg: 2018 IndianaMap 3-in leaf-off orthophoto tight crop (N lean exposing stepped Chancel roof)
- audit/massing_university_church_84b2a1b/second_pass/sources/ESRI-Z20_ortho_gis_fid797_overlay.jpg: stitched Esri z20 orthophoto with registered GIS FID 797 V00-V19 overlay
- audit/massing_university_church_84b2a1b/second_pass/sources/LIDAR-2018_heightmap_and_sections.jpg: 2018 Indiana 3DEP QL2 LiDAR heightmap + E-W cross-sections
- audit/massing_university_church_84b2a1b/second_pass/sources/GIS-FID797_local_plan_and_bays.jpg: measured manifest-local coordinate plan & architectural bay diagram

Verified:
- Cardinal orientation & wing chronology (`D1`, `D2`): geotagged `COMMONS-PAN-2013`, `PINOLA-2023`, `PURDUE-DB464`, `DEBRIS-1959/1960/1963/1965`, `IND-ORT-2023`, `OSM-300547969`, and `OEP-UC-2026` prove the 4-column portico (`V15-V16`) faces due South (`-Y`) onto W. North St on the **1959 West Sanctuary (`UC 114`)**, connected by a **1-storey 6-bay North Connector** (`V05-V12`) and **NE Bell Tower** (`-8.73, +10.54`) to the **2-storey + basement 1939 Westminster East Wing** (`V07-V11`)
- 2018 QL2 3DEP LiDAR (`in2018_30001885_12`, `10,571` clipped points, `z0 = 187.75 m NAVD88`, rigid offset `dx = +0.79 m, dy = -0.65 m`): measured Nave eave `10.64 m` / ridge `15.44 m` (`30.0 deg`, `RMS 0.026 m`), Portico apex `14.08 m`, North Chancel roof `13.55 m`, Connector eave `4.00 m` / ridge `7.72 m` (`29.7 deg`) + chimney `7.93 m`, 1939 East Wing eave `9.76 m` / ridge `13.80 m` (`29.9 deg`, `RMS 0.034 m`) + North chimney `15.55 m`, and Bell Tower cornice `17.42 m`, lantern `20.80 m`, copper collar `23.55 m`, and finial orb `32.28 m` (matching `DEBRIS-1960` photogrammetric `32.27 m` within `0.01 m`; cross top `33.62 m`)
- Per-face schedules verified on all public elevations: `F-S1` (7 steps, 4 Doric cols + 2 antae, 3 white 8-panel double doors, center broken swan's-neck pediment + urn, 3 `4x3` gallery windows, `5x5` pediment oculus), `F-E1` (3 tall round-arched `3x6`+fanlight windows + south brick pilaster), `F-W1` (5 tall round-arched windows in `DEBRIS-1959` + 5 basement window-wells in `IND-ORT-2023`), `F-N1` (windowless North Chancel wall per `DEBRIS-1962-INT` + NW exit door in `ROADSCHOOL-P1`), `T-1` (`3x6` flush limestone belfry grids + 4 corner urns + swag lantern + 8-sided/12-tier verdigris copper spire), `F-S2` (6-bay limestone loggia `[3x3 win, door, three 4x3 wins, door]` + switchback ADA ramp in `PURDUE-DB464`), `F-S3` (8 steps, double doors + 4-pane transom, plaque, Chippendale balustrade, 3-part Palladian window inside 2-storey white arch, 2 oval keystoned oculi + 2 carved urn-pediment blind limestone tablets in `DEBRIS-1963`), and `F-W3` (5 exposed stacks + 1 junction stack of basement + F1 `6-over-6` + F2 `6-over-6` windows in `DEBRIS-1960` & `PURDUE-DB464`)
- 2026 extant status verified via `OEP-UC-2026` (Rev. `04/09/2026`): standing active academic facility (`UC 114` 273 seats, `UC B014` 75 seats; East Wing leased)
- File size & JSON validation checks: all 16 JPEGs in `audit/massing_university_church_84b2a1b/second_pass/sources/` are `70-930 KB` (`<= 2-3 MB` limit), and `json.load()` succeeded on `reference_index.json` and `viewpoint_log.json`

Unverified:
- Ground-level window counts on the private North parking-lot walls (`F-N2` Connector rear `V05-V06` and `F-N3` East Wing North gable `V07-V08` below the verified `13.80 m` gable & `15.55 m` chimney) and narrow East service-alley wall (`F-E3` `V08-V09` facing Kappa Sigma, between the 2 verified `ROADSCHOOL-P1` stairwell exit doors): no public ground photos exist (unofficial Street View endpoints excluded per rules)
- Direct ground-level photographs of the Bell Tower North & West `3x6` belfry faces (`z = 8.14..15.77 m`): modeled by 4-sided Georgian steeple symmetry from verified S/E faces and `IND-ORT-2018/2023` overhead views
- Original 1939 / 1959 architect name (`newchauncey.org` & `archives.lib.purdue.edu` finding aids returned HTTP 403; zero geometric impact)

Skipped (out of scope):
- Interior layout modeling (`mode: exterior_only`, `AGENT_BRIEF.md` §1.6; interior sources recorded in `README.md` §7 solely for project tracking and to prevent false multi-floor slabs behind tall Nave windows)
- Editing `.blend` assets, builder scripts (`modular/buildings/`), or launching Blender (`SESSION_2026-12-08.md` §C research-only rules)

Concerns:
- None blocking construction: the first-pass asset (`buildings/purdue_university_church.blend`) is completely superseded by `D1-D10` and requires a clean rebuild in manifest-local coordinates (`origin [323.893982, -140.809845]`, all geometry `z >= 0.00 m`, zero external brush library links).
```
