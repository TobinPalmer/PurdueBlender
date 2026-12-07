# Mechanical Engineering — exterior discrepancy checklist (r0 → r1)

The r0 baseline renders are in `baseline/`. Matched comparison strips are in `comparisons_r1/` (`r0_compare_*` and `r1_compare_*`).

| # | r0 discrepancy (first pass) | Evidence | r1 status |
| --- | --- | --- | --- |
| 1 | The whole complex is one footprint extruded to a flat 18.5 m, and the five wings are not distinguished | M13, M10, LiDAR (r0 roof MAE 4.05 m) | **Fixed**: separate 1932 / 1929 / 1942–48 / Gatewood volumes at their LiDAR heights (r1 MAE 0.51 m) |
| 2 | Orthophoto pasted on a flat roof instead of roof geometry | M10, M13 | **Fixed**: hipped tile roofs with a dark crown (1932), central gable (1929), flat parapets (1942/48), hipped ring roofs with light wells (Gatewood) |
| 3 | Box-like roofs in the first r1 draft | LiDAR breaklines, M10 | r1 used per-side LiDAR band widths and a skewed courtyard; **superseded in r2** by the user's 0/45/90° plan with equal bands (item 11). East block, penthouse and metal box remain on the 39° building axis |
| 4 | Uniform four-row window grid on every face | M01, M02, M12, 2015 photo | **Fixed**: per-wing families. 1932: basement, heavy water table, two tall six-light floors and a short top floor. Gatewood: narrow, large and short rows. 1929: wide industrial windows. 1942/48: two floors plus basement |
| 5 | Historic portal centred on the facade and undersized | M13, 2015 photo, M01 | **Fixed**: in the pavilion 4th–5th bay from the NE corner, with broad carved surround, fanlight grid, name panel, crest and triple top windows |
| 6 | Gatewood portal and pilaster rhythm missing | M02, M12, GIS steps | **Fixed**: GIS pilaster planes, 4 bays + upper bay + portal; square piers, lintel, keystone, brick tympanum |
| 7 | No spandrel panels, piers or water table on the 1932 wing | 2015 photo, M01 | **Fixed**: piers, herringbone panels, stone water table, cornice, copper downpipes |
| 8 | Interior estimated floor slabs at 13.5 m poked above the low wings once heights were corrected | — | **Removed** (interior not part of the exterior pass) |
| 9 | Brick too orange/pink in the first r1 draft | M01, M02, 2015 photo | **Adjusted** to darker red-brown (old) and orange-red (Gatewood). Absolute colour is still uncalibrated |
| 10 | GIS south / west edges of Gatewood disagree with LiDAR by 1.2–2.7 m | LiDAR | r1 resolved toward LiDAR. **r2 regularised** to 45° rectangles per user direction, with walls within about 1 m of both |
| 11 | r1 skewed courtyard / uneven hip bands / GIS sawtooth on the east block (user review in Blender) | user direction 2026-10-30 | **Fixed in r2**: 0/45/90° plan, equal hip bands, sunken wells kept, user's staircase wall |
| 13 | West wing not square; side entrance and loading dock missing (user review of r2) | user review, LiDAR | **Fixed in r3**: GIS north-south west wall with the well following it; vestibule and dock from LiDAR boxes |
| 15 | West-wing light well too small and inset on all four sides (user review of r3 against an aerial) | user aerial, LiDAR | **Fixed in r4**: pentagon well reaching the courtyard wall and north rim, with a 45° north-west cut |
| 14 | Detached block south of the east block (user review) | GIS FID 107, LiDAR, 2025 Exponent photo | r3: not modelled (separate `american_railway_building` asset). **Added in r5** at the user's direction: GIS footprint, LiDAR roof 9.15 / parapet 9.65, photo-based SE entrance; window bays estimated. The master duplicate needs coordinator action |
| 12 | Independent review r01 (5.90/10): Gatewood portal bay, pavilion windows, 1942 door slab, portal soffit and lettering, sill/coping z-fighting, gutter colour, band alignment | `review_r01/` | **Fixed in r2**; see `change_log.md`. r2 has not been independently reviewed |

## Open items (not resolved in r4)

- The faces listed as estimated or unseen in `coverage_matrix.md`.
- The exact 1942 east-entrance position.
- Current (post-2025) accessible ramps and rails at both portals. These are site features and were not modelled.
- Light-court infill (4.6 m) outside FID857.
- Carved ornament on the historic portal, which is only approximated with stepped stone blocks and rings.
- Photo-matched camera poses are estimates.
