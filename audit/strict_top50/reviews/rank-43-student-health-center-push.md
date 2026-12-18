# Student Health Center (PUSH) · Round 4

**9.0 exterior · 7.2 interior · 8.1 combined** · 2026-12-18 · Codex, Tobin

PUSH · Purdue University Student Health Center · 601 Stadium Mall Drive · GIS 274

[Library](../../../modular/buildings/student_health_center_push_1200c3b.blend) · SHA-256 `8d04a62a8d36df8d17353ec8b9fa17120e3be2c7c3101c3b2e83830a6dbcdbfc`

[Score record](../grades/2026-12-18-cycle-004/43.json) · [Round 3](../grades/2026-12-18-cycle-003/43.json) · [Baseline](../grades/2026-12-18/43.json) · [Inspection](../grades/2026-12-18-cycle-004/43/inspection.json) · [Section settings](../grades/2026-12-18-cycle-004/43/sections.json)

A and B show two columns of pale framed windows above the basement. Six upper openings now have stone returns and continuous glazing seals. The profiles are estimates. A [Blender check](../../../scripts/photo_upgrades/push_window_check.py) sampled two offset grids per opening. Of 304,500 rays, 10,014 previously passed through gaps. None passed through in the saved revision. All twelve pane centers remained unobstructed. M uses identical cameras and lights. The [lobby check](../grades/2026-12-18-cycle-004/43/route.json) found no floor breaks across 11,070 samples. The steep 0.84 m rise over 1.99 m and the accessible route remain unverified. The interior is unchanged.

Blender 5.3.1 reopened the saved file. Mesh copies validated, bounds and asset collection remained unchanged, and no external paths or linked libraries were found.
Section S shows the long axis and cross wing. The main-floor check-in and laboratory have distinct views, but the section does not verify the precise internal room boundaries.

## Comparison

![Earlier and revised northwest windows](../grades/2026-12-18-cycle-004/43/comparison.jpg)

## Exterior

| Criterion | Award | Sources → views | Assessment |
|---|---:|---|---|
| Openings and glazing | 2.7/3 | A,B,F → K,L,V,M | The pale stone returns now run from the outer trim to the sash on the six upper openings of the short end. The dark pane edges are continuous. The actual depth and reflections remain uncertain in A and B. |
| Entry and character | 2.4/2.5 | B,C,F → V | The stepped pale fascia and recessed horizontal joint now follow C. Both ends meet the walls. The apparent overhang and lengths of the brick returns remain uncertain. |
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

- Moderate · medium confidence · B,C,F → V · Compare the dark joint width and overhang with a closer service photograph. Verify asymmetric wall lengths and rail details before changing the dock.
- Major · medium confidence · H,I → V,S · The model now has continuous floor surfaces across both joins. The 0.84 m rise over 1.99 m is very steep. Verify the lab and desk levels, stair and accessible route from a public plan or matched photographs before changing the layout.
- Moderate · low confidence · H,I → V · Keep the exam and imaging fixtures provisional. Use public room photographs before revising their dimensions.
- Moderate · medium confidence · A,B → K,L,M · Verify the sill projection and glazing reflectance from a closer daylight view. Check the low windows separately before extending this profile.

## Evidence and views

No matched public photographs for exam furnishing, confidential rooms or boardroom. Those details are estimates.
The published pages establish services and levels. They do not validate finishes or prove that the laboratory is on the correct level in the model.
Floor rays do not verify game collisions, headroom, accessible travel or the actual floor plan. The route starts clear of the lobby table, 0.75 m closer to the Welcome Desk than the original review camera.

### Sources

- [A · gsv_ne_nw_end.jpg](../../../audit/student_health_center_push_1200c3b/second_pass/sources/gsv_ne_nw_end.jpg)
- [B · gsv_nw_end_closeup.jpg](../../../audit/student_health_center_push_1200c3b/second_pass/sources/gsv_nw_end_closeup.jpg)
- [C · gsv_sw_ramp_closeup.jpg](../../../audit/student_health_center_push_1200c3b/second_pass/sources/gsv_sw_ramp_closeup.jpg)
- [D · gsv_sw_univ_mid.jpg](../../../audit/student_health_center_push_1200c3b/second_pass/sources/gsv_sw_univ_mid.jpg)
- [E · indiana_2023_push_orthophoto.jpg](../../../audit/student_health_center_push_1200c3b/second_pass/sources/indiana_2023_push_orthophoto.jpg)
- [F · purdue_push_exterior_2020.jpg](../../../audit/student_health_center_push_1200c3b/second_pass/sources/purdue_push_exterior_2020.jpg)
- [G · official_purdue_buildings_wgs84_snapshot.json](../../../research/second_pass/shared/official_purdue_buildings_wgs84_snapshot.json)
- [H · appointments](https://www.purdue.edu/push/appointments/)
- [I · clinical-lab.php](https://www.purdue.edu/push/services/purdue-community/clinical-lab.php)

### Views

- [V · views.jpg](../../../audit/strict_top50/grades/2026-12-18-cycle-004/43/views.jpg)
- [S · section.jpg](../../../audit/strict_top50/grades/2026-12-18-cycle-004/43/section.jpg)
- [K · 24.jpg](../../../audit/strict_top50/grades/2026-12-18-cycle-004/43/24.jpg)
- [L · 25.jpg](../../../audit/strict_top50/grades/2026-12-18-cycle-004/43/25.jpg)
- [M · comparison.jpg](../../../audit/strict_top50/grades/2026-12-18-cycle-004/43/comparison.jpg)

- Google Street View, see gsv_meta.json.
- Indiana 2023 orthophoto and Purdue 2020 entrance photograph.
- Purdue PUSH appointments and clinical laboratory pages, accessed 2026-12-18. These establish location and function only.
- Purdue GIS snapshot. Repository sources checked 2026-12-18.
