# Student Health Center (PUSH) · Round 3

**8.9 exterior · 7.2 interior · 8.1 combined** · 2026-12-18 · Codex, Tobin

PUSH · Purdue University Student Health Center · 601 Stadium Mall Drive · GIS 274

[Library](../../../../../modular/buildings/student_health_center_push_1200c3b.blend) · SHA-256 `fcd58399a8cb3c33a4e944d102139aa7886450c4dbdf253db9eb2f9b18dbaa1a`

[Score record](../../2026-12-18-cycle-003/43.json) · [Round 2](../../2026-12-18-cycle-002/43.json) · [Baseline](../../2026-12-18/43.json) · [Inspection](../../2026-12-18-cycle-003/43/inspection.json) · [Section settings](../../2026-12-18-cycle-003/43/sections.json)

C shows a pale lip above a shadow line at the southwest loading canopy. The modeled lip projects 23 mm beyond the previous edge. A 44 mm recessed band separates the two pale faces. Dimensions and materials are estimates. The original 6 mm and 10 mm gaps at the wall ends now have 2 mm of overlap. All 54 [profile samples and 18 wall checks](../../2026-12-18-cycle-003/43/canopy.json) passed using the [Blender check](../../../../../scripts/photo_upgrades/push_canopy_check.py). M uses identical cameras and lighting. The [lobby probe](../../2026-12-18-cycle-003/43/route.json) again flagged no floor breaks across 11,070 samples. H names the main floor for check-in and I names the ground floor for the lab. Neither establishes the 0.84 m rise over 1.99 m or an accessible route. The interior remains unchanged.

Blender 5.3.1 reopened the saved file. Mesh copies validated, bounds and asset collection remained unchanged, and no external paths or linked libraries were found.
Section S shows the long axis and cross wing. The main-floor check-in and laboratory have distinct views, but the section does not verify the precise internal room boundaries.

## Comparison

![Earlier and revised southwest canopy](../../2026-12-18-cycle-003/43/comparison.jpg)

## Exterior

| Criterion | Award | Sources → views | Assessment |
|---|---:|---|---|
| Openings and glazing | 2.6/3 | A,B,F → V | The regular windows and glazed entrance align. On the short end the openings appear flatter and less recessed than B. |
| Entry and character | 2.4/2.5 | B,C,F → K,L,M,V | The stepped pale fascia and recessed horizontal joint now follow C. Both ends meet the walls. The apparent overhang and lengths of the brick returns remain uncertain. |
| Massing and roof | 1.9/2 | B,C,E → V | Long brick bar, shallow roof and low extension agree with E. Roof openings are visually estimated. |
| Materials and relief | 1.2/1.5 | A,B,F → V | Pale courses track the brick wall. Masonry variation and the dark strip at the base are subdued. |
| Elevation consistency | 0.8/1 | A,B,C,F → V | Paired approaches support both ends. The service connection is partly occluded. |

## Interior

| Criterion | Award | Sources → views | Assessment |
|---|---:|---|---|
| Layout and circulation | 2.2/3 | H,I → V,S | Separate check-in and lab approaches are plausible. The long corridor and stair placement have no equivalent published plan in this set. |
| Distinctive rooms | 1.9/2.5 | H,I → V | Welcome Desk and clinical laboratory are clearly differentiated. Internal departmental adjacency and CAPS appearance are less certain. |
| Equipment and furnishings | 1.3/2 | H,I → V | The exam bench and cabinets indicate function. Clinical fixtures and imaging equipment are estimates rather than verified matches. |
| Finishes and lighting | 1.0/1.5 | H,F → V | The light entrance is plausible through the glazing. The consistently pale corridor palette and repeated furniture are weakly supported. |
| Walkthrough consistency | 0.8/1 | H,I → V,S | The stair and sloped landing meet the upper corridor without a floor break. H and I establish service names and levels only. Neither the steep slope nor the modeled relative elevations are confirmed. |

## Remaining findings

- Moderate · medium confidence · B,C,F → K,L,M,V · Compare the dark joint width and overhang with a closer service photograph. Verify asymmetric wall lengths and rail details before changing the dock.
- Major · medium confidence · H,I → V,S · The model now has continuous floor surfaces across both joins. The 0.84 m rise over 1.99 m is very steep. Verify the lab and desk levels, stair and accessible route from a public plan or matched photographs before changing the layout.
- Moderate · low confidence · H,I → V · Keep the exam and imaging fixtures provisional. Use public room photographs before revising their dimensions.

## Evidence and views

No matched public photographs for exam furnishing, confidential rooms or boardroom. Those details are estimates.
The published pages establish services and levels. They do not validate finishes or prove that the laboratory is on the correct level in the model.
Floor rays do not verify game collisions, headroom, accessible travel or the actual floor plan. The route starts clear of the lobby table, 0.75 m closer to the Welcome Desk than the original review camera.

### Sources

- [A · gsv_ne_nw_end.jpg](../../../../../audit/student_health_center_push_1200c3b/second_pass/sources/gsv_ne_nw_end.jpg)
- [B · gsv_nw_end_closeup.jpg](../../../../../audit/student_health_center_push_1200c3b/second_pass/sources/gsv_nw_end_closeup.jpg)
- [C · gsv_sw_ramp_closeup.jpg](../../../../../audit/student_health_center_push_1200c3b/second_pass/sources/gsv_sw_ramp_closeup.jpg)
- [D · gsv_sw_univ_mid.jpg](../../../../../audit/student_health_center_push_1200c3b/second_pass/sources/gsv_sw_univ_mid.jpg)
- [E · indiana_2023_push_orthophoto.jpg](../../../../../audit/student_health_center_push_1200c3b/second_pass/sources/indiana_2023_push_orthophoto.jpg)
- [F · purdue_push_exterior_2020.jpg](../../../../../audit/student_health_center_push_1200c3b/second_pass/sources/purdue_push_exterior_2020.jpg)
- [G · official_purdue_buildings_wgs84_snapshot.json](../../../../../research/second_pass/shared/official_purdue_buildings_wgs84_snapshot.json)
- [H · appointments](https://www.purdue.edu/push/appointments/)
- [I · clinical-lab.php](https://www.purdue.edu/push/services/purdue-community/clinical-lab.php)

### Views

- [V · views.jpg](../../../../../audit/strict_top50/grades/2026-12-18-cycle-003/43/views.jpg)
- [S · section.jpg](../../../../../audit/strict_top50/grades/2026-12-18-cycle-003/43/section.jpg)
- [K · 24.jpg](../../../../../audit/strict_top50/grades/2026-12-18-cycle-003/43/24.jpg)
- [L · 25.jpg](../../../../../audit/strict_top50/grades/2026-12-18-cycle-003/43/25.jpg)
- [M · comparison.jpg](../../../../../audit/strict_top50/grades/2026-12-18-cycle-003/43/comparison.jpg)

- Google Street View, see gsv_meta.json.
- Indiana 2023 orthophoto and Purdue 2020 entrance photograph.
- Purdue PUSH appointments and clinical laboratory pages, accessed 2026-12-18. These establish location and function only.
- Purdue GIS snapshot. Repository sources checked 2026-12-18.
