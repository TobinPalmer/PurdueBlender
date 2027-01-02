# BHEE (Electrical Engineering) interior audit

**Grade: F for interior accuracy (D+ for massing).** The shell is about right. The inside is mostly a made-up repeating grid, not this building.

Graded: 2027-01-01. Nothing was changed in the model.

## What was compared
- Model: master scene BHEE interior and `modular/buildings/build_electrical_engineering_second_pass.py`, checked with top views, section cuts and object bounds.
- Plans: Purdue Maps & Records CAD sheets dated 2017-09-18 (B, 1, 2, 3; not in this repo), `references/BHEE_existing_floor_plans_MSKTD.pdf` (B, G, 1, 2, 3), `references/BHEE_EE_revised_study_MSKTD_2015.pdf`, `references/BHEE_floor_plan_BOT_exhibit_2022.pdf`.
- Accuracy: positions read off plots are about +/-1 m. Wings: "SE" is the annex side, "NW" is the far side.
- Age caveat: the plans predate the 2022+ renovation. The 2022 exhibit marks most of the main block "to be renovated" and EE129, the connector, annex and link corridors "not in scope". Findings in those out-of-scope areas are the firmest.

## What the model gets right
- Main block (~67.5 x 55 m), annex (~18.4 x 37.5 m) and the ~12 m gap between them match within ~0.5 m.
- EE129 sits in the courtyard with the stage to the SW, raked rows and three seat blocks.
- Grand stair 1S01 is at the NE front. SW corner stairs 1S04 and 1S05 are close to plan.
- 2F correctly leaves the SW bar as roof, and there is a bridge on the NW side.

## Critical
1. **Interior stairs missing.** Mid-wing stairs S02 (NW wing) and S03 (SE wing) do not exist on any floor. Plan positions, model plot metres: S02 about (97, 31), S03 about (35, 34). Two of the main egress stairs are gone.
2. **Annex stairs on the wrong side.** S08 and S09 are at the outer (SE) end of the annex, about x=4 in plot metres. The model puts both about 14 m away, on the connector side (x~18).
3. **All three elevators misplaced.** E01 (NW wing, near the NE end): model is ~21 m off. E03 (connector): ~16 m off. E02 (SW corner): ~7 m off.
4. **Room layouts are invented.** Partitions are a generic grid, identical on 2F and 3F. Room count, sizes, shapes and uses do not follow the plans on any floor.
5. **Annex 2F is fabricated.** The model shows a double-height atrium with glass rail and lounge furniture. The plans show a full floor: offices and cubicles (280 suite / 271-290), restrooms and two stairs.
6. **Basement missing entirely.** Plans show annex rooms B070-B087, corridors BH05/BH11, stair BS09 and the SW B066 rooms.
7. **Restrooms missing.** None on 1F, 2F or 3F. Only one ground-floor restroom is modelled; ground RR 54 (NW wing) is absent.

## Floor by floor
### Ground
- Missing NE front row: GA office 20, student lounges 22/24, TA help 26, offices 30-36, research 38/40. Model has a few large cells and a generic lounge.
- SW bar labs 69, 67, 65, 63, 61, 57, electrical room 62, 64/57A-C and dock 06 are replaced by four equal bays with identical benches.
- NW wing suite (42-52, RR 54, stair GS05, GH02) and SE wing (rooms 08-18, classroom 05, server 7B, mechanical 23, GH03) are arbitrary cells with table sets. Classroom 05 has no raked floor.
- Mechanical room 29 under the hall is absent.
- Annex: plans show physical plant 72, B70/B70A and corridor GH11. Model shows generic HV, server and robotics furniture.

### First floor
- **Major:** tiered classroom 117 missing. Classroom 115 and conference room 118 missing.
- **Major:** NW suite 144-157 around corridor 1H09 (about 14 small offices) is just table sets. Lab 139 missing.
- **Major:** reception suite 122A-M and admin offices 130-135C are not modelled as rooms.
- **Major:** SW labs 159-167 and 162/164 do not match. Link corridor 1H04 beside the hall is missing.
- **Major:** annex rooms 172-193 and corridor 1H11 do not match. Check the shape and stepping of classroom 170.
- **Minor:** gold lounge and alumni wall appear where the 2015/2017 plans show offices. This may be correct post-renovation; it needs a dated source.

### Second floor
- **Major:** NE classrooms 222, 224, 226, 234, 236, VIP room 238 and research 220C/230/232 are missing or wrong.
- **Major:** NW suite 246-268 with conference 249/A-D is not modelled. Long room 241/241B is missing.
- **Major:** SE labs 206, 207, 215, 217, help rooms 208/209 and mechanical 211 are replaced by equal small cells.
- **Major:** connector room 270 (2017 sheets), lobby 2H10 and its stair are missing; only a narrow sky gallery exists.
- **Minor:** check the SW mechanical penthouse footprint against the sheet (long single penthouse).

### Third floor
- **Major:** the two largest rooms, GA office 306 (SE end) and lab 350 (NW end), are chopped into small cells.
- **Major:** office rows 322A-326B and 330-338, cluster 313A-H, seminar 317 and suite 348A-G do not exist.
- **Major:** corridor layout (3H01-3H06) does not match; large rooms 344/345/347/349 are missing.
- **Major:** grand stair arrival at 3F reads as a stub.

## Geometry
- **Major:** EE129 is ~23.5 m wide in the model against ~19.5-20 m on the plans (about 18% too wide).
- **Major (verify):** connector depth is ~13.5 m, matching the GIS polygon and the 2015 plan. The 2017 sheets draw it ~21 m deep, and aerial imagery in `sources/` suggests at least ~18 m.
- **Minor:** courtyard link roofs/ceiling slabs around the hall read as four green slabs in section.

## Existing renders
- `05` grand stair from ground: blank sloped soffit and plain walls, reads unfinished.
- `07` "EE129 auditorium": does not show the auditorium (camera sits in brick/roof geometry). Broken render.
- `06` annex atrium: shows the fabricated space in Critical 5.

## Other
- **Minor:** no room numbers or wayfinding; only three building signs.
- The r06 changelog's walkthrough completeness claim does not hold up against these plans.

## Fix order (for whoever takes it on)
Stairs and elevators, annex 2F, per-floor partitions from the sheets, restrooms, basement, EE129 width, connector depth.

## Fix pass (not re-graded)

The interior in `modular/buildings/electrical_engineering.blend` was rebuilt from the plan sheets
(`modular/buildings/plan_interiors/ee.py`). The old `BHEE_Int_*` objects, the green room trim, lab chairs and
instrument panels were removed. Exterior meshes are unchanged. The master campus file was not touched.

Addressed:
- Floors 1-3 partitions and doors from the EE-1/2/3 vector sheets; basement from EE-B (excavated parts only).
- Ground floor partitions traced by hand from the MSKTD existing ground plan.
- Stairs S01-S05 and S07-S09 at plan positions, elevators E01-E03, restroom partitions on floors 1-3.
- Annex 2F is a full floor again (atrium removed). 2F roof with mechanical penthouse; 3F without wings that are roof.
- Classrooms 117 and 170 have tiered rows. EE129 uses the plan width.

Approximate or open:
- Ground floor: hand traced (about 1 m), no room numbers, no door swings, no restroom fixtures.
- Connector: sheets draw it about 22 m deep, the shell is about 13.5 m, so connector rooms are squeezed. Needs a decision.
- Stair runs, tier heights, floor heights and seating are estimates. Rooms are unfurnished.
- Classroom 05 raked floor is not modelled. Stray roof outline lines may remain as walls on 2F.
- Plans date from 2015/2017 and predate the 2022+ renovation.
- Saved renders of this building are out of date.

Follow-up (2027-01-01, requested by the owner):
- Door openings: openings (no door leaves) were cut into sealed rooms, mostly on the ground floor; positions are assumed, not from plans. A few small enclosures on the third floor and basement may remain closed.
- Textures: brick, stone and noise shaders were baked to packed image textures (colours and brick sizes taken from the
  existing materials) so they show in viewports and glTF exports. Interior floors, walls, stairs and wood use generic
  finishes that are not sourced from photos. Script: `modular/buildings/plan_interiors/texture.py`.

## Second fix pass, 2027-01-01 (not re-graded)

- Addressed: room 168's glazed wall to lobby 1H10; basement rooms B056M/N; the ground floor is now extracted from the MSKTD
  sheet image (the earlier hand trace used a wrong sheet transform and sat several metres off); classroom 05 / EE129 has a
  raked floor with seat rows.
- Exterior change: the connector's courtyard face (BHEE_Ext_Conn*) was moved 8.4 m out, from ~13.5 m to ~22 m deep, to
  match the 2017 sheets and the aerial imagery in sources/ (~21 m). The 2015 plan and GIS polygon said 13.5 m. No other
  exterior object changed. Script: `modular/buildings/plan_interiors/conn.py`.
- Approximate: rake direction and step heights in classroom 05; ground floor has no room numbers and sparse small rooms
  may be missing where the sheet is unclear.
- Currency: modelled from the pre-renovation 2015/2017 sheets. The 2022 BOT exhibit marks most of the main EE block for
  renovation, so the built layout may differ today; no post-renovation plan is available here.
