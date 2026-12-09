STATUS: DONE_WITH_CONCERNS

Changed:
- research/second_pass/buildings/american_railway_building/interior_layout.md: created full interior construction brief covering floor count (2 storeys, 0 basements), brick-calibrated slab/soffit datums (2F floor z=2.84 m, 1F soffit 2.50 m, 2F black deck 6.85 m), 6-photo camera registration, per-floor room zoning, interior material linear-RGB table, through-glazing schedule, and r02 interior discrepancies I01-I08
- research/second_pass/buildings/american_railway_building/coverage_matrix.md: added Section 2 interior space/system x source matrix (9 interior rows across S02-S25) and updated NW interior-outward sash citations and bounded gap list
- research/second_pass/buildings/american_railway_building/discrepancy_checklist.md: appended Part C (I01-I08) active interior discrepancies between r02's 291 first-pass placeholder objects and the verified 2017 renovation, preserving Part A (D25-D29) and Part B (D01-D24)
- research/second_pass/buildings/american_railway_building/README.md: updated Section 4 interior summary to link interior_layout.md (S21-S25) and correct the stair/Teal Shaft location from Corner B to Corner D (SW-NW)
- research/second_pass/buildings/american_railway_building/viewpoint_log.json: updated V08 with campus-background-verified camera directions for spoint_00/01/03/04 and added V15 for Purdue CoE 2018 Re-Envisioning p.11 interior views (S22a, S22b)
- research/second_pass/buildings/american_railway_building/research_report.md: updated report for the interior evidence pass (Changed / Verified / Unverified / Skipped / Concerns + exterior/interior action register)
- audit/american_railway_building/second_pass/reference_index.json: clarified spoint_00/04 camera directions in S05/S17 and indexed S21-S25 (post-2017 Structurepoint & Re-Envisioning interior photos, 2015 Existing plans/SMAS schedules/Code study, scale diagram, and OEP/OMEGA RAIL 114 records)
- audit/american_railway_building/second_pass/sources/interior_structurepoint_00_2f_looking_sw.jpg: downscaled S21a (1440x815) 2F open studio photo from Corner A looking SSW across SE arches 1-6, SW arch, lockers, cubicles, black plenum/white baffles, and Corner D stair rail
- audit/american_railway_building/second_pass/sources/interior_structurepoint_04_2f_looking_wsw.jpg: downscaled S21b (1600x789) 2F open studio photo from Corner B looking WSW across SW rect-arch-rect, Corner D Teal Shaft, and NW arches 6-2
- audit/american_railway_building/second_pass/sources/interior_structurepoint_01_1f_teaming_to_sw.jpg: downscaled S21c (1600x789) 1F view from Corner A glass Teaming Room looking SW across 6 Touchdown Desks to Corner C 3 oak doors, SW EXIT door, Work Cafe, and Corner D Teal Stair
- audit/american_railway_building/second_pass/sources/interior_structurepoint_03_1f_work_cafe_stair.jpg: downscaled S21d (1600x789) 1F view of Corner D 8+8 steel/cable/oak switchback stair, under-stair sink cabinet, Teal Shaft, waterfall Work Cafe island, and NW bays 3-4
- audit/american_railway_building/second_pass/sources/interior_purdue_reenvisioning_2018_pods_and_2f.jpg: S22 (1520x940) composite of newly extracted Re-Envisioning.pdf p.11 interior photos (S22a 1F Corner A Teaming Room + NE Focus Booth; S22b 2F NW aisle looking SW to Corner D stair & SW arch) plus S02 p.104 pre-2015 corridor inset
- audit/american_railway_building/second_pass/sources/study_plan_existing_1f_2f_and_schedules.jpg: S23 (1600x1180) composite of S02 pp.98-99 2015 Existing 1F & 2F plans and pp.102-103 SMAS room schedules (101-110/1H01/1S01, 201-206/2H01/2S01)
- audit/american_railway_building/second_pass/sources/diagram_asbuilt_2017_interior_floorplans.jpg: S24 (1600x1100) metric scale 1F & 2F as-built layout and brick-course-calibrated vertical section diagram

Verified:
- `python -c "import json; [json.load(open(p, encoding='utf-8')) for p in ['audit/american_railway_building/second_pass/reference_index.json', 'research/second_pass/buildings/american_railway_building/viewpoint_log.json']]; print('JSON_OK')"` -> `JSON_OK`
- `python -c "import pathlib; s=pathlib.Path('audit/american_railway_building/second_pass/sources'); bad=[f.name for f in s.glob('*.jpg') if f.stat().st_size>3*1024*1024]; print('IMG_OK', len(list(s.glob('*.jpg'))), bad)"` -> `IMG_OK 34 []` (7 new source JPEGs added, 162-260 KB each, well within the ~12-image / 2-3 MB budget)
- Campus-background triangulation across `S06` (`aerial_esri_z19_overlay.jpg`), `S11 4K`, `S21a-d`, and `S22a-b`: proves `spoint_00` looks SSW (Potter red areaway lean-to on SE, WALC north gable on SW) and `spoint_04` looks WSW (WALC on SW, Gatewood flat brick wall on NW), fixing the dog-leg `8+8` steel/cable/oak switchback stair and full-height Teal Shaft at **Corner D (`SW-NW`, `x_sw=0.40..3.75, v_se=4.95..7.88 m`)**, where its `z=1.46 m` mid-landing directly matches the stair seen from outside through `SW` ground-left `u_SW=1.91 m` in `S11 4K`
- Brick course counts (`0.0715 m/course`) in `S21a`, `S21d`, and `S22b`: prove `2F` finished floor is `z=2.84 m` (`8` brick courses + `0.09 m` cove base below `z=3.48 m` upper sills, resolving `r02`'s `z=3.33-3.52 m` sill collision), `1F` soffit is `z=2.50 m` (`2` courses above `z=2.35 m` 1F window heads), and `2F` matte-black deck is `z=6.85 m` (`8` courses above `z=6.28 m` outer rowlock crowns, right below the `7.10-7.60 m` NW attic louver)
- Zero-basement / slab-on-grade verification across 5 independent sources: `S23` (`p.25` Gerdes Code Study `'1926 Two (2) story building'`), `S02` (`pp.97, 101, 204`: `Basement N/A / 0 SF`; `p.115`: `'above slab on grade'`), and `S25` (`Purdue OEP BEP` under-stair shelter note)

Unverified:
- Post-2017 CAD as-built floor-plan sheet from Purdue SMAS / internal ME BEP portal (login-gated; open & glazed spaces on both floors are directly photographed in `S21a-d` and `S22a-b` within `+/-0.20-0.35 m` photogrammetric tolerance)
- Internal fixture/furniture arrangement behind closed medium-oak doors of the `1F` **Corner C** Restroom/Mechanical core (`x_sw=0.40..6.35, v_se=0.40..3.45 m`) and **Corner B** OMEGA Student Org Office `RAIL 114` / retained `BDF 109` (`x_sw=9.25..15.45, v_se=0.40..2.85 m`; external partition bounds, 3 oak doors, `BDF 109` `97 SF` retention per `S02 p.116`, and exterior frosted/shaded window backing are verified; internal splits are labelled `[Est]`)
- Direct ground-level exterior photograph of the blank lower NE brick wall behind `FID 110` (`u_NE=5.1-8.28 m`), exact condenser model inside `FID 110`, and post-2017 ground-level exterior close-up of NW brick bays 1-3 (sash of NW ground bays 1-5 and upper bays 2-6 are verified from inside in `S21b, S21d, S22a`)
- Dimensioned architectural section sheet (all exterior and interior vertical datums are photogrammetric + brick-course-counted anchored to 2018 LiDAR coping `9.66 m +/- 0.03 m`)

Skipped (out of scope):
- Editing `modular/buildings/american_railway_building.blend`, builder `.py` scripts, `status.json`, `HANDOFF.md`, shared files, or running Blender (`SESSION_2026-12-08.md` section C research-only rules)

Concerns:
- Earlier exterior-only notes (`README.md` old Section 4, `S05`, `S17`, `V08`) assumed `spoint_00` faced NE and placed the Teal Shaft at `Corner B`; campus-background registration against `S06` and `S11 4K` proves `spoint_00/04` face SSW/WSW and the stair + Teal Shaft sit at **Corner D (`SW-NW`)**. All dossier files (`interior_layout.md`, `README.md`, `coverage_matrix.md`, `discrepancy_checklist.md`, `viewpoint_log.json`, `reference_index.json`) are now updated so the builder does not place the stair at the wrong end.
- `r02`'s inherited `RAIL_Interior_Second_Floor` slab (`z=3.33-3.52 m`) sits `0.68 m` too high and intersects the `z=3.48 m` upper window sills; moving it to `z=2.68-2.84 m` (`I01`) is essential for the interior pass.

---

## Combined Exterior (`D25`–`D29`) & Interior (`I01`–`I08`) Action Register for `r03`

| ID | Scope | Target Correction | Evidence |
| --- | --- | --- | --- |
| **I01** | Interior Levels | Move `2F` slab from `3.33–3.52 m` to **`z = 2.68–2.84 m`**; keep `1F` slab at **`z = 0.02–0.08 m`** (`0` basements, `z >= 0`). | `S21a, S21d, S22b, S24` |
| **I02** | Interior Stair | Build **Corner D** `8+8` slate-blue steel/cable/oak dog-leg stair (`mid-landing z=1.46 m` behind `u_SW=1.91 m`) + full-height **Teal Shaft** (`3.45..4.35, 4.55..5.45`). | `S11 4K, S21a–d, S22b` |
| **I03** | Interior 1F Rooms | Build **Corner A** sliding-glass Teaming Room (round oak table), **NE** sliding-glass Focus Booth (`u_NE=4.18 m`), **Corner C** `3`-oak-door Restroom/Mech core, and **Corner B** `RAIL 114` + `BDF 109`. | `S21c, S22a, S23, S25` |
| **I04** | Interior Ceilings | Build `1F` matte-white plenum (`2.68 m`) + grey soffit (`2.50 m`), `2F` matte-black open deck (`6.85 m`) + black spiral ducts, and white hanging acoustic baffles + low-emission linear LEDs. | `S21a–d, S22a–b` |
| **I05–I08** | Interior FF&E / Finishes | Under-stair oak sink + tile backsplash, waterfall Work Cafe island (`6` orange stools), `6` 1F Touchdown Desks, `20` 2F grey/frosted cubicles & hot desks, `2` locker banks, `4` white pilasters, exposed brick + parquet carpet, and window roller shades. | `S21a–d, S22a–b, S10, S11 4K` |
| **D25–D28** | Exterior Polish (`9.50 -> 10.0`) | 4-class brick chroma/contrast (`S20`), clear Low-E glass on SW upper flanking + ground-left (`D26`), `r=0.122 m` saucer RLM sconces (`D27`), shouldered SW door surround + 4-stone tablet + corner caps + cornice ashlar joints (`D28`). | `S11 4K, S10, S03, S20` |
