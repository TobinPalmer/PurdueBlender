# knoy_hall r02: L1 room-fill plan (work in progress, not built yet)

Written 2026-12-08 01:25Z at the coordinator's pause. Addresses the r01 reviewer draft deduction "L1 sparse" (0.35), "no interior doors on L1" and the open L1 sight lines in the dry4 `glass_clearance` diagnostic. Nothing below is in the builder yet.

## Source and method

- Source: Liu dissertation Fig. 3.19(d), Knoy 1st-floor plan, `audit/knoy_hall/second_pass/sources/liu_dissertation_fig3_19d_knoy_ground_plan.jpg` (held by the research lead; read-only for the modeler).
- Registration: 4-point similarity on ring corners v26, v25, v14, v24 (`tools/liu_l1_zoom.py`), rms 0.15 m. Wall positions read with `tools/liu_l1_profiles.py` (median neutral-darkness profiles across strips; `LIU_INK=red LIU_THR=6` follows the red circulation trajectory). Wall accuracy about +-0.3-0.5 m. Every wall below is an **estimate** and must be labelled so in the builder and `change_log.md`.
- Room "dots" in the figure are room-number labels (one per room).
- Analysis files (cache, not committed): `cache/knoy_hall/iter/l1fill/` (prof_s*.txt, prof_ne*.txt, prof_traj.txt, liu_*.jpg crops).

## Frames

- NE wing uses a 45-degree frame: u = (x+y)/sqrt2, v = (y-x)/sqrt2; back: x = (u-v)/sqrt2, y = (u+v)/sqrt2.
- NE ring in uv: NW face v9-v10 at v 28.76 (u 6.4-11.8); tower v10-v13 u 11.8-15.0 out to v 32.4; NW_13_14 v 28.9-29.2 (u 15-36.6); NE14 u 36.7; J15 v 19.5; NE16 u 29.6-30.1 (v 10.4-19.5); J17 v 10.4; NE18 u 26.5-27.2 (v 1.4-10.4); J19 v 1.4; NE20 u 23.4-24.0 (v -7.8..1.4); SED face v -7.85 (u 6.2-24); west face v8-v9 x -15.75; SEDr door u 21.13.

## NE wing corridors (walls from ink profiles, centrelines from the red trajectory)

- E1: v -3.95..-1.75 (trajectory -3.0..-3.3), u ~0 to the E2 junction.
- E2: u 18.05..20.25 (trajectory 19.15), v -1.75 up to v 21-22.85 (meets W3); probably continues SE to the SED door (u 19-22).
- W1: v 13.35..15.40, u 0..5.35 (joins the N-S west corridor x -12.2..-9.9, which ends at y 8.5, to W2).
- W2: u 5.35..7.55, v 15.4..22.85.
- W3: v 22.85..24.80 (trajectory 23.9), u 5.35..~20; beyond u 18 it drifts to v ~21.5 toward stair A.
- Inner block (W2/W3/E2/E1) already has the first-pass trace grid (trace 17-26): keep it.

## Proposed NE wing walls (t 0.12-0.15)

- NW strip: long wall v 24.8 (u 7.55..~20-24); cross walls u 8.80, 11.80, 14.05, 17.20, 20.30, 23.60 from v 24.8 to the face. Near stair A / zone B (u 24-36) cross walls u 24.9, 28.9, 30.55, 32.85, 35.75 north of the drifting corridor (its NW wall ~v 22.5); lower confidence. Room u 11.8-14.05 = 2E02 hoistway lobby (door on the lobe SE side, v ~28.9).
- West cluster (NW of W1, SW of W2): cross walls v 18.9, 22.4, 25.9 (face to u 5.35); u 1.9 and -1.6 (v 15.4 to the face). Label dots at (-14.8, 20.2), (-12.7, 18.5), (-10.2, 15.5) agree.
- SE strip (E1 SE wall v -3.95 to the SED face): dividers u ~2.25, 11.80, 16.85; E2 continuation walls u 18.05 / 20.25 to the SED door; 22.5. u 2.25-11.8 open (large room).
- NE strip (E2 NE wall u 20.25 to the NE faces): cross walls v -0.80, 2.40, 5.60, 8.80, 12.00, 15.15, 18.35 (3.2 m rhythm, clear in the profiles).
- Keep the open concourse x -9.9..+4.0, y -2.7..+9.0 free of walls.
- Room 155 (BoilerMAKER): the research lead's polygon [(4.2,2.2),(10.0,-1.2),(16.2,5.2),(10.4,11.0)] crosses the E1 corridor in Liu. Plan: put the 155 fit-out in the SE strip (u 4.5..15, v -7.8..-3.95) and log the deviation, or send RESEARCH REQUEST 14.

## South block walls (axis-aligned)

- West row (rooms x -15.5..-12.3): corridor west wall x -12.3 for y -42.45..-33.25 and -30.15..-14.4; dividers y -46.30 (south end), -42.45, -39.80, -36.35, -33.25 | west-entrance passage y -33.25..-30.15 | -30.15, -27.05, -23.80, -20.70, -17.40, -14.40.
- West corridor x -12.3..-9.9; east wall x -9.9 for y -40..+5.2, skipping ELEV_FRONT and the lift alcove (x -9.9..-9.14, y -0.42..+1.99).
- South row (rooms y -46.2..-42.1): corridor south wall y -42.1 (x -12.3..13.0, skip Core_C x 13.04..15.58, y -45.38..-40.90); dividers x -11.85, -8.90, -5.75, -2.60, 0.65, 3.85, ~7.0, ~10.2. Corridor y -42.1..-39.8 (trajectory -40.95).
- East corridor x 10.5..12.65 (trajectory 11.8). East row (x 12.65..16.5): dividers y -42.55/-39.45, -36.1, -32.85, -29.50, -25.55, -22.45.
- Mid column (x 7.3..10.5): dividers y -39.75, -36.05, -32.95, -29.60, -26.65, -23.05; west wall x ~7.0-7.3.
- Lab block: south wall y -39.8 (x -9.9..10.5); 106/114 division x -3.0/-3.1; 114 classroom north wall y -32.8 (x -3.1..4.2). Check against first-pass trace 00 (y -41.32, likely the corridor centre: drop with a logged reason if it contradicts Liu) and traces 08/09 (y -35.73 / -27.93).
- Core (RESEARCH ANSWER 12): WC 199 east wall x -12.2 (y -6.5..-2.45) and south wall y -6.5 (x -17..-12.2); 1U02 south wall y -1.85 (x -9.9..-2.0); 45-degree wall (-9.9, 5.2)->(-2.0, -2.7); room walls y -6.8 (x -9.9..-2.0), y -12.0 (x -9.9..-1.8), x -2.0 (y -9.5..-1.85); SE corridor walls (-1.8,-5.8)->(7.2,-14.8) and (0.2,-4.4)->(7.2,-11.4). Avoid LOBBY_RECT, ELEV_RECT, HALL_CUT and the stair rects.

## Builder plan

1. Pure-python data module (no bpy) so the overlay tool and the builder share one list, e.g. `modular/buildings/build_knoy_hall_l1_rooms.py`: walls as ((ax,ay),(bx,by),t) plus door centres on corridor walls (0.9 m gaps, one per room, ~1.0-1.5 m from a room corner).
2. Check: write the list as JSON `[ax,ay,bx,by]` and overlay it: `$env:LIU_TRACE="0"; python audit/knoy_hall/second_pass/tools/liu_l1_zoom.py <cache>/iter/r02c/parts_r00.json <cache>/iter/l1fill <prop.json>` (add `LIU_CROPS="liu_p_nw.jpg:-17:12:8:40:30;liu_p_e.jpg:-1:-5:24:22:30"` for the NE wing). Adjust until walls sit on Liu's lines.
3. `process_partitions` (after the stair-B hall walls): new MB "KNOY2_L1_Rooms_Walls", `add_walls(..., 1, L1_WALLS, G.FFL[1], G.FFL[1] + 3.02, mat1, st)`, pre-clipped against the L1 cuts with `seg_minus_rect(p, q, grow_rect(r, hw))` (add_walls clips only to the footprint). Mark HANDLED and add to INFO["created"].
4. New MB "KNOY2_L1_Doors": leaves 0.9 x 0.05 x 2.10 in the gaps (interior door material `KNOY_Interior_Door_Neutral_Estimate` if present), headers FFL+2.13..+3.02 over each gap.
5. Verify: py_compile, `build_knoy_hall_geometry.py --selftest`, express `--quick --dry` run into `cache/knoy_hall/iter/dry5/`, `tools/summ_build_log.py ... --full glass_clearance,fixture_stair_check,partition_stats`: open L1 rays should drop; fixture clashes stay 0. Then a render check of plan_L1 and through-glass views.
6. Cross walls that end on L1 glazing: consider snapping them to the nearest mullion (within the +-0.5 m plan tolerance).
