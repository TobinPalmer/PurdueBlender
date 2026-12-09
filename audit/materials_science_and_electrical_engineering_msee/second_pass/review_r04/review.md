# Independent Visual Review — Materials Science and Electrical Engineering (MSEE, `r04`)

- **Building:** R12 Materials Science and Electrical Engineering (`materials_science_and_electrical_engineering_msee`)
- **Revision:** `r04`
- **Asset:** `modular/buildings/materials_science_and_electrical_engineering_msee.blend` (2,045,767 bytes, real `.blend` file)
- **Verified SHA-256:** `9f76c4bb66c841eea27c05ace21b4b9a52688695eb3fdc552e37243514e5a8f0` (exact match to `r04/fresh_open_check.json` and `r04/builder_log.json`)
- **Mode:** `exterior_and_interior`
- **Reviewer:** `rev-w1-c` (independent visual review)
- **Reviewed at:** `2026-12-08T17:42:00Z`
- **Exterior Score:** **9.45 / 10.0** (up from `r03` 8.90)
- **Interior Score:** **9.15 / 10.0** (up +1.90 from `r03` 7.25)
- **Accepted (10.0/10 threshold, both exterior & interior + all gates):** **No (`accepted: false`)**

---

## Gate Summary

| Gate | Result | Notes |
| --- | --- | --- |
| `identity` | **pass** | Exact SHA match on real `.blend` matching `r04/fresh_open_check.json` and `r04/builder_log.json`. |
| `reference_coverage` | **pass** | ~88% of exterior perimeter + signature interiors documented; complete 13 official + 46 extra + 15 comparison render set delivered in `r04`. Remaining lower SE end-wall gap & cache-only NE/NW photos reflected in rubric deductions. |
| `no_unresolved_material_discrepancy` | **pass** | Every `r03` material defect (coplanar Brown-wall vertical stripes, black ceiling seam, low `3.60 m` Brown wall height, faceted spine column, glowing daylight lanterns, PH1 NE extent, missing `r03` views) is cleanly fixed. |
| `reopen` | **pass** | `r04/fresh_open_check.json` (Blender 5.3.0) confirms clean reopen (691 objects / 690 meshes). |
| `collection` | **pass** | `Asset_materials_science_and_electrical_engineering_msee` with `AssetRoot` at identity. |
| `portability` | **pass** | 0 linked libraries, 0 external images, 72 procedural materials. |
| `no_footprint_regression` | **pass** | GIS FID 646 exact rectangle (`corner_fit_residual = 0.0055 m`), `z_min = -0.02`, unchanged footprint digest `df592292...`. |

---

## Exterior Assessment (9.45 / 10.0)

| Criterion | Awarded | Max | Key Drivers |
| --- | ---: | ---: | --- |
| Windows and openings | 2.75 | 3.0 | Full `r04` close-ups confirm crisp fenestration; deducted for unphotographed lower SE end wall & cache-only NE/NW photo sheets (-0.15), plus SW central arch bay still keeping a center double door vs `BEP_MSEE_PLAN_1F`/`PB2751` 3 fixed bays and bright sky see-through at corner vestibule doors in `e_SW`/`e_NE` (-0.10). |
| Signature architecture | 2.40 | 2.5 | Crisp SW arch/fanlight, modillion cornice, trapezoidal eared alcove lintels, `0.70 m` recessed bridge doors, frosted bronze sconces, and NE 3-part curved portal; estimated NE bow depth & uncommitted NE/NW/SE comparison photos (-0.10). |
| Proportions, wings, roof & silhouette | 1.95 | 2.0 | PH B (`-3.0..6.5`) & PH A (`0.5..7.0`), domed tank, NW piping, and SE hatch match `ESRI_z20_vs_roof.jpg` cleanly; minor NW rooftop vent/piping simplification & estimated bow depth (-0.05). |
| Materials, color & depth | 1.40 | 1.5 | Much richer russet brick and weathered terracotta tile up close; brick still reads slightly browner/smoother at full-elevation distance (`M01_vs_m_M01.jpg`) and stone trim slightly uniform pale cream (-0.10). |
| Whole-building consistency | 0.95 | 1.0 | Cohesive across all 13 official views, 4 elevations, and 11 close-ups; minor deduction for unphotographed lower SE wall, uncommitted NE/NW photo comparisons, and unaligned `DD19` 50/50 overlay scale (-0.05). |
| **Total** | **9.45** | **10.0** | |

### What separates Exterior from 10.0
1. Convert the SW central arch bay from a double door (`arch_door: 1`) to fixed glazing matching the flanking central bays per `BEP_MSEE_PLAN_1F` & `EARCHIVES_PB2751`, and tune corner vestibule glazing so full-elevation views don't show bright sky-blue hollows.
2. Add subtle macro warm-russet brick & limestone variegation for elevation distance, and scale-align the `DD19` 50/50 overlay.
3. Public evidence limit: lower SE brick wall below/SW of EE skybridge remains unphotographed.

---

## Interior Assessment (9.15 / 10.0)

*Scope exclusion:* Basement (`B`, including B012) and Sub-basement (`SB`) are documented in `interior_layout.md` as fully below grade and excluded per brief 1.5 (`sp_render` ground constraint).

| Criterion | Awarded | Max | Key Drivers |
| --- | ---: | ---: | --- |
| Floor levels and slabs | 2.95 | 3.0 | All 6 cutaways & 3 floor plans confirm clean 1F–3F slabs, 2F galleries, double-height well, core stair (`88 risers`), and SE stair; minor chunky ceiling soffit step boxes flanking SW vestibules (-0.05). |
| Layout follows evidence | 2.70 | 3.0 | Complete partitioned 1F–3F layouts (`p_1F`–`p_3F`) & calibrated 1F spine; outer 1F/2F/3F plans unavailable (-0.15), plus monolithic pitch-black `i_rack_2F`, sparse `i_jog_3F`/`i_core_2F`, single vs double NW lobby door, and SW center arch door (-0.15). |
| Signature interior spaces | 1.75 | 2.0 | Coplanar Brown-wall stripes & ceiling seams completely fixed! Remaining: low-contrast right half of `"Max W. Brown Atrium"` lettering & flat-white ring chandeliers (-0.10), dark/cavernous lower Rice Design Studio with dim lettering & clipped whiteboard (-0.10), slightly schematic Starbucks interior (-0.05). |
| Materials, ceilings & lighting | 1.75 | 2.0 | Clean glossy VCT corridors, zero glazing blowouts, smooth charcoal columns; deducted for pitch-black monolithic `i_rack_2F` + dim lower Rice Studio / blown-out whiteboard (-0.15), boxy protruding left-wall frames in `i_corridor_2F`/`3F`/`i_jog_3F` and thin dark recess doorway threshold line (-0.10). |
| **Total** | **9.15** | **10.0** | |

### What separates Interior from 10.0
1. Brighten the lower half of Rice Design Studio (`i_rice`, `i_rice_band`), tame the clipped whiteboard, brighten the plum band, and boost contrast/size of `"Bill and Shirley Rice Design Studio"`.
2. Replace the solid pitch-black monolithic box in `i_rack_2F` with detailed ventilated server racks and proper lighting.
3. Lift `"Max W. Brown Atrium"` brushed-metal lettering contrast & cool light blue-grey wall value, soften ring chandelier diffuser shading, flush-mount boxy corridor frames in `i_corridor_2F`/`3F`/`i_jog_3F`, add elevator indicators in `i_core_2F`, and close the hairline dark threshold under the elevator-recess door.
