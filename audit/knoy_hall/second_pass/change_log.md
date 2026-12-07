# Knoy Hall second pass: change log

Asset `modular/buildings/knoy_hall.blend`, collection `Asset_knoy_hall`, root `AssetRoot_knoy_hall` (identity), scene `Building_knoy_hall`. Local frame unchanged (metres, +X east, +Y north, origin at the manifest placement origin [218.3895, 44.1200]).

## r01 (2026-12-07)

- **SHA-256** `2dfb059bc7f3e28ef7a703356dae9ede4596f940a1997db5ffebe3201d8e1ce5`, 1,017,538 bytes (compressed).
- **Counts:** 228 objects (227 mesh + AssetRoot), 172 unique meshes (linked duplicates for benches and stair flights), 41 materials, 41,795 unique verts.
- **Base asset:** first-pass r00 `45e8c72b96205df43fc0bd89251e2766fc4c754ce14d6e4b257eccf33cbe1016` (git history; exact copy `cache/knoy_hall/assets/r00_45e8c72b9620.blend`). The builder opens the base so the first-pass interior (partitions, doors, fixtures, stairs, columns) is carried over and corrected rather than deleted.
- **Builders:** `modular/buildings/build_knoy_hall_second_pass_r01.py` + geometry module `modular/buildings/build_knoy_hall_geometry_r01.py` (pure Python ring/zone/level data, `--selftest`). Reproduce with
  `python audit/second_pass_rossen_next30/tools/run_blender.py --building knoy_hall -- <r00 base .blend> --python modular/buildings/build_knoy_hall_second_pass_r01.py -- --out <abs .blend> --log <abs build_log.json>` (checks the base SHA).
- **Exact copy:** `cache/knoy_hall/assets/r01_2dfb059bc7f3.blend`. Build log: `r01/build_log.json`; reopen check: `r01/fresh_open.json`.

### Removed first-pass objects (rebuilt)

`KNOY_Exterior_Masonry_Walls`, `KNOY_Fenestration_Ribbon_Glass`, `KNOY_Fenestration_Bronze_Mullions`, `KNOY_Facade_Brick_Spandrels_R17`, `KNOY_Entrances_And_Canopies`, `KNOY_Entrance_Sign_Lettering`, `KNOY_Roof_Mechanical_Penthouse`, `KNOY_Roof_PV_28Panel_Array_R6`, `KNOY_Roof_PV_Racking_R6`, `KNOY_FloorSlab_Basement`, `KNOY_FloorSlab_L1_Ground`, `KNOY_FloorSlab_L2`..`L5`, `KNOY_FloorSlab_RoofDeck`. Eight first-pass doors that fell outside the stepped L3/L4 footprints (`KNOY_L3_TypicalPlan_Door_13/14`, `KNOY_L4_TypicalPlan_Door_01/03/10/12/13/14`). Kept unchanged: `KNOY_Footprint_Reference_Wire` (vertex digest e98182cd..., 30 verts) and `KNOY_Plaza_Paving_And_Site` (material toned to mid-grey concrete so it no longer reads as a white plinth).

### Exterior (discrepancy items 1-5, 10-12, 15, 16)

- **Massing by zone** from the verified ring (v0..v28): 1-storey entrance block, SED wing and the two west bumps (roof 4.40 / 5.32), stepped 2-, 3- and 4-storey NE terraces (roofs 9.79 / 14.27 / 18.73), 4-storey south block and west bar, penthouse on the west bar (22.40) and the NW stair/elevator tower. Heights from LiDAR roof clusters (`lidar_zones.json`).
- **Walls:** red-brown modular brick (procedural brick texture, subdued light mortar) with real openings, reveals and recessed glass; pale cream limestone copings on every parapet and setback.
- **Windows:** face-by-face ribbon-window schedule with bronze frames and mullion rhythm, glass-like glazing (reflection + transmission) so the interior reads faintly. Photographed E/SE/NE faces follow the photos; S/W/N/NW schedules are estimates (no public photos).
- **Main entrance (east ENT face):** recessed porch u 7.12..11.72 with a dark porch ceiling, pale trim along the bottom edge of the brick fascia, a 4-leaf bronze storefront 2.65 m back and inner vestibule doors at 4.55 m; silver serif letters "KNOY HALL OF TECHNOLOGY" (7.4 m) centred on the fascia above.
- **Approach walk (new):** landing plus 1:20 ramp heading south-east from the porch (bearing 35 deg south of east), 4.0 m clear, low brick walls (top surf + 0.47) with limestone caps and black pipe rails on posts, ending 12.5 m out; brick planter and a round concrete pot beside the walk near the porch.
- **Roof:** membrane slabs per zone, 28 PV modules (14 x 2) on tall A-frame racks near the south parapet, lower solar-thermal row and pavers, rooftop mechanical units, penthouse with air handlers inside.
- **Flags:** flagpole on the tower roof with the US flag above the Indiana flag.
- **Doors:** west-face service doors with stoops at the two REA site-plan access markers (faces TW/NW and SWB_N).
- **West bumps** (ring v4-v8 and v27-v1) kept as 1-storey brick volumes because they are part of the verified footprint (documented uncertainty, item 15).

### Interior (discrepancy items 6-9, 13, 14)

- Floor levels re-set to FFL 0.45 / 4.92 / 9.39 / 13.86 / 18.33 (14'-8" floor-to-floor; L2 + 0.40 = R1 roof 5.32). Slabs rebuilt per storey footprint with stair holes for cores A, B and C; no below-grade geometry (basement documented in `interior_layout.md`, not modelled).
- First-pass partitions rebuilt at the new levels and clipped to each storey footprint (L1 45, L2 176, L3 156, L4 128 pieces); pieces inside the vestibule/lobby removed; doors, fixtures and stairs moved to the new levels; stair core C moved inside the south wall; L1-L2 flights added for cores A, B and C (linked duplicates).
- Column components dropped where they sat inside the porch/lobby or elevator shaft or within 0.6 m of the facade (5 pieces); column tops clipped under the roofs.
- Acoustic ceilings L1-L4 with emissive troffers (2.44 x 3.05 m grid plus a corridor gap-filler: 224 / 197 / 174 / 126), VCT floors, terrazzo lobby.
- Lobby: brick walls and piers, blue lockers, blue rail, tables and chairs; elevator shaft (CMU) with doors; 53 teaching-lab benches (linked duplicates) in the central south labs.
- Everything parented to `AssetRoot_knoy_hall`.

### Portability

90 URL custom properties removed (first-pass `source_url`/`source` props), 10 unused materials and 1 font purged; no images, no linked libraries.

### Evidence used

`reference_index.json` (LiDAR roof zones, Esri z20 + IndianaMap orthophotos, Purdue campus bldg75 aerial, Gateway 2018 p24/p38, Polytechnic featured photo, HIST152, Purdue Archives PPBUC01785/01786, REA Gateway site plan, 2017 PV news photo), dossier and `interior_layout.md`.

### Remaining uncertainties / estimates

- S, W, N and NW facade opening schedules (no public photos).
- Approach-walk bearing and length (from p38/HIST152 viewpoints and the REA plan), porch width (multi-photo estimate).
- Rooftop unit positions, lobby furniture, elevator position, lab-bench layout, ceiling grid.
- West bumps (verified footprint vs current imagery).
